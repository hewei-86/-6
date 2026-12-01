from __future__ import annotations

import base64
import binascii
import mimetypes
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx
from sqlalchemy.orm import Session

from .config import settings
from .db import SessionLocal
from .membership_service import refund_tryon_quota
from .models import TryonJob

MAX_IMAGE_BYTES = 10 * 1024 * 1024


class JimengError(RuntimeError):
    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        self.code = code


def _media_root() -> Path:
    root = Path(settings.media_root)
    if not root.is_absolute():
        root = Path(__file__).resolve().parents[1] / root
    root.mkdir(parents=True, exist_ok=True)
    return root


def _relative_url(path: Path) -> str:
    root = _media_root()
    relative = path.relative_to(root).as_posix()
    return f"/media/{relative}"


def public_media_url(relative_url: str | None) -> str | None:
    if not relative_url:
        return relative_url
    if relative_url.startswith("http://") or relative_url.startswith("https://"):
        return relative_url
    return f"{settings.public_base_url.rstrip('/')}{relative_url}"


def _local_path(relative_url: str) -> Path:
    relative = relative_url.removeprefix("/media/")
    return _media_root() / relative


def decode_image(value: str) -> tuple[bytes, str, str]:
    """Return bytes, extension and mime type. Accepts data URLs or raw base64."""
    mime = "image/jpeg"
    encoded = value.strip()
    if encoded.startswith("data:"):
        header, _, encoded = encoded.partition(",")
        if ";base64" not in header:
            raise ValueError("图片必须是 base64 data URL")
        mime = header[5:].split(";")[0] or "image/jpeg"
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("图片 base64 解析失败") from exc
    if not raw:
        raise ValueError("图片为空")
    if len(raw) > MAX_IMAGE_BYTES:
        raise ValueError("单张图片不能超过 10MB")
    ext = mimetypes.guess_extension(mime) or ".jpg"
    if ext == ".jpe":
        ext = ".jpg"
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"
    return raw, ext, mime


def save_input_image(user_id: int, job_id: str, role: str, value: str) -> tuple[str, bytes, str]:
    raw, ext, mime = decode_image(value)
    folder = _media_root() / "ai-tryon" / str(user_id)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{job_id}-{role}{ext}"
    path.write_bytes(raw)
    return _relative_url(path), raw, mime


def _data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    encoded = base64.b64encode(path.read_bytes()).decode()
    return f"data:{mime};base64,{encoded}"


def _prompt_for(user_prompt: str) -> str:
    base = (
        "保持第一张参考图（手照）中的手型、肤色、手指数量、甲缘、戒指或袖口、背景、"
        "拍摄角度和光线完全不变，只把五片甲面替换为第二张参考图中的美甲款式、颜色和质感。"
        "甲片要自然贴合真实甲床，保留真实指甲高光、甲缘过渡和皮肤纹理；"
        "不要改变手型、不要新增手指、不要拼贴或换手。"
        "写实美妆摄影，3:4 竖幅近景，画面干净。"
    )
    extra = user_prompt.strip()
    return f"{base} {extra}".strip()[:2000]


def _error_for(body: dict[str, Any], status_code: int) -> JimengError:
    error = body.get("error") if isinstance(body.get("error"), dict) else {}
    code = str(error.get("code") or body.get("code") or "")
    message = str(error.get("message") or body.get("message") or "").strip()
    if code == "ModelNotOpen" or "not activated" in message.lower():
        return JimengError(
            "即梦 / Seedream 图片模型未开通：请到火山方舟控制台开通「即梦AI-图片生成4.0」后重试",
            code,
        )
    if code in {"InvalidEndpointOrModel.NotFound", "InvalidEndpointOrModel"}:
        return JimengError("即梦模型不可用：请检查 JIMENG_MODEL 是否已开通并有权限", code)
    if code in {"AuthenticationError", "Unauthorized"} or status_code in (401, 403):
        return JimengError("即梦 / 火山方舟 API Key 无效或没有图片生成权限", code)
    if code in {"AccountOverdue", "QuotaExceeded"} or "balance" in message.lower():
        return JimengError("即梦账户额度不足或已欠费，请充值后重试", code)
    if message:
        return JimengError(f"即梦生成失败：{message}", code)
    return JimengError(f"即梦生成失败（HTTP {status_code}）", code)


def _request_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {settings.jimeng_api_key}",
        "Content-Type": "application/json",
    }


def _download_result(url: str, job_id: str) -> str:
    folder = _media_root() / "ai-tryon" / "results"
    folder.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=120, follow_redirects=True) as client:
        response = client.get(url, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        content_type = response.headers.get("content-type", "image/jpeg")
        ext = mimetypes.guess_extension(content_type.split(";")[0]) or ".jpg"
        if ext == ".jpe":
            ext = ".jpg"
        path = folder / f"{job_id}-{uuid4().hex}{ext}"
        path.write_bytes(response.content)
    return _relative_url(path)


def run_ai_tryon_job(job_id: int) -> None:
    db: Session = SessionLocal()
    try:
        job = db.get(TryonJob, job_id)
        if not job or job.status not in {"submitted", "processing"}:
            return
        if not settings.jimeng_api_key:
            raise JimengError("服务端未配置 JIMENG_API_KEY")
        if not job.hand_asset_url or not job.reference_asset_url:
            raise JimengError("缺少手照或美甲参考图")

        hand_path = _local_path(job.hand_asset_url)
        reference_path = _local_path(job.reference_asset_url)
        user_prompt = str((job.fidelity_settings or {}).get("prompt", ""))
        payload = {
            "model": settings.jimeng_model,
            "prompt": _prompt_for(user_prompt),
            "image": [_data_uri(hand_path), _data_uri(reference_path)],
            "size": "1536x2048",
            "response_format": "url",
            "watermark": False,
        }

        job.status = "processing"
        db.commit()

        with httpx.Client(timeout=180) as client:
            response = client.post(
                f"{settings.jimeng_base_url.rstrip('/')}/images/generations",
                headers=_request_headers(),
                json=payload,
            )
            body = response.json() if response.content else {}
            if response.status_code >= 400 or body.get("error"):
                raise _error_for(body, response.status_code)

            items = body.get("data") or []
            if not items or not items[0].get("url"):
                raise JimengError("即梦返回成功但没有图片 URL")

            job.provider_job_id = str(items[0].get("request_id") or items[0].get("id") or job.id)
            job.result_asset_url = _download_result(str(items[0]["url"]), str(job.id))
            job.status = "succeeded"
            job.finished_at = datetime.utcnow()
            db.commit()
    except JimengError as exc:
        if job:
            job.status = "failed"
            job.error_message = str(exc)[:1000]
            job.finished_at = datetime.utcnow()
            refund_tryon_quota(db, job)
            db.commit()
    except Exception as exc:  # noqa: BLE001 - background task must never crash the server
        if job:
            job.status = "failed"
            job.error_message = f"AI 一键穿戴任务异常：{type(exc).__name__}"[:1000]
            job.finished_at = datetime.utcnow()
            refund_tryon_quota(db, job)
            db.commit()
    finally:
        db.close()
