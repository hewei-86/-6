from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .models import AdminUser, PhonePassword, User
from .security import decode_access_token

bearer = HTTPBearer(auto_error=False)


def _token_payload(credentials: HTTPAuthorizationCredentials | None, kind: str) -> dict:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="请先登录",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        payload = decode_access_token(credentials.credentials)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="登录已失效，请重新登录",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    if payload.get("kind") != kind:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="没有访问权限")
    if kind == "user" and payload.get("auth_method") not in {"phone", "password"} and not settings.demo_login_enabled:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="请使用手机号登录")
    return payload


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    payload = _token_payload(credentials, "user")
    user = db.get(User, int(payload["sub"]))
    if not user or user.status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账号不可用")
    if payload.get("auth_method") == "password":
        credential = db.get(PhonePassword, user.id)
        if credential is None or credential.version != payload.get("password_version"):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码已更新，请重新登录")
    return user


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User | None:
    if credentials is None:
        return None
    try:
        return get_current_user(credentials, db)
    except HTTPException:
        return None


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> AdminUser:
    payload = _token_payload(credentials, "admin")
    admin = db.get(AdminUser, int(payload["sub"]))
    if not admin or admin.status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="管理员账号不可用")
    return admin


def client_meta(request: Request) -> tuple[str, str]:
    forwarded = request.headers.get("x-forwarded-for")
    ip = (forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "")) or ""
    return ip, request.headers.get("user-agent", "")
