from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import patch

import httpx
from fastapi import HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import SecretStr
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.config import settings
from app.db import Base
from app.deps import get_current_user
from app.main import app
from app.models import UserIdentity
from app.routers.user import demo_login
from app.schemas import DemoLoginRequest
from app.security import create_access_token, decode_access_token


class PhoneAuthTests(TestCase):
    phone = "13800001234"
    url = "https://push.spug.cc/sms/test-template"

    def setUp(self):
        self.assertIn("/api/v1/auth/sms/send", set(app.openapi()["paths"]))
        self.assertIn("/api/v1/auth/sms/verify", set(app.openapi()["paths"]))
        from app.routers import phone_auth

        self.auth = phone_auth
        self.engine = create_engine("sqlite://")
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine)
        self.addCleanup(self.db.close)
        self.now = datetime(2026, 12, 1, 12)
        self.enterContext(patch.object(self.auth, "utcnow", side_effect=lambda: self.now))
        self.enterContext(patch.object(settings, "spug_sms_url", SecretStr(self.url)))
        self.provider = self.enterContext(patch.object(httpx, "post"))
        self.provider.return_value = httpx.Response(200, json={"code": 200}, request=httpx.Request("POST", self.url))
        self.request = Request({"type": "http", "client": ("127.0.0.1", 9000), "headers": []})

    def send(self):
        value = self.auth.send_code(self.auth.PhoneRequest(phone=self.phone), self.request, self.db)
        self.assertNotIn("code", value)
        return self.provider.call_args.kwargs["json"]["code"]

    def verify(self, code):
        return self.auth.verify_code(self.auth.CodeRequest(phone=self.phone, code=code), self.db)

    def assert_http(self, status, action):
        with self.assertRaises(HTTPException) as failure:
            action()
        self.assertEqual(failure.exception.status_code, status)

    def test_first_login_creates_account_and_next_login_reuses_it(self):
        code = self.send()
        self.assertRegex(code, r"^[0-9]{6}$")
        self.assertEqual(self.provider.call_args.args, (self.url,))
        self.assertEqual(self.provider.call_args.kwargs["json"], {"to": self.phone, "code": code})
        first = self.verify(code)
        self.assertTrue(first["registered"])
        self.assertNotIn(self.phone, str(first["user"]))
        self.assertEqual(decode_access_token(first["access_token"])["auth_method"], "phone")
        self.assert_http(400, lambda: self.verify(code))
        self.now += timedelta(seconds=60)
        second = self.verify(self.send())
        self.assertFalse(second["registered"])
        self.assertEqual(first["user"]["id"], second["user"]["id"])
        self.assertEqual(len(self.db.scalars(select(UserIdentity)).all()), 1)

    def test_cooldown_and_expiry(self):
        code = self.send()
        self.assert_http(429, self.send)
        self.now += timedelta(seconds=300)
        self.assert_http(400, lambda: self.verify(code))
        self.assertEqual(self.provider.call_count, 1)

    def test_five_wrong_codes_block_the_valid_code(self):
        code = self.send()
        wrong = "000000" if code != "000000" else "999999"
        for _ in range(5):
            self.assert_http(400, lambda: self.verify(wrong))
        self.assert_http(400, lambda: self.verify(code))

    def test_provider_failure_does_not_activate_code(self):
        self.provider.return_value = httpx.Response(200, json={"code": 500}, request=httpx.Request("POST", self.url))
        self.assert_http(502, self.send)
        code = self.provider.call_args.kwargs["json"]["code"]
        self.assert_http(400, lambda: self.verify(code))
        self.assert_http(429, self.send)

    def test_ip_limit_is_shared_across_phone_numbers(self):
        with patch.object(self.auth, "IP_DAILY_LIMIT", 1):
            self.send()
            self.phone = "13900001234"
            self.assert_http(429, self.send)
        self.assertEqual(self.provider.call_count, 1)

    def test_production_never_accepts_demo_login_or_old_demo_token(self):
        registered = self.verify(self.send())
        user = registered["user"]
        token = create_access_token(user["id"], "user")
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
        with patch.object(settings, "environment", "production"), patch.object(settings, "allow_demo_login", True):
            self.assert_http(404, lambda: demo_login(DemoLoginRequest(handle=user["handle"]), self.db))
            self.assert_http(401, lambda: get_current_user(credentials, self.db))
            credentials.credentials = registered["access_token"]
            self.assertEqual(get_current_user(credentials, self.db).id, user["id"])

    def reset_password(self, code, password):
        self.assertIn("/api/v1/auth/password/reset", set(app.openapi()["paths"]))
        return self.auth.reset_password(self.auth.PasswordResetRequest(
            phone=self.phone, code=code, password=password,
        ), self.db)

    def password_login(self, password):
        self.assertIn("/api/v1/auth/password/login", set(app.openapi()["paths"]))
        return self.auth.password_login(self.auth.PasswordLoginRequest(
            phone=self.phone, password=password,
        ), self.request, self.db)

    def test_existing_sms_account_can_set_optional_password(self):
        sms = self.verify(self.send())
        self.assert_http(401, lambda: self.password_login("first password"))
        self.now += timedelta(seconds=60)
        code = self.send()
        self.assert_http(422, lambda: self.reset_password(code, "short"))
        configured = self.reset_password(code, "first password")
        self.assertFalse(configured["registered"])
        password_session = self.password_login("first password")
        self.assertEqual(sms["user"]["id"], password_session["user"]["id"])
        self.assertEqual(decode_access_token(password_session["access_token"])["auth_method"], "password")
        self.assertEqual(self.provider.call_count, 2)

    def test_password_reset_requires_unused_sms_code_and_revokes_password_sessions(self):
        code = self.send()
        self.reset_password(code, "first password")
        old_token = self.password_login("first password")["access_token"]
        self.assert_http(400, lambda: self.reset_password(code, "second password"))
        self.now += timedelta(seconds=60)
        self.reset_password(self.send(), "second password")
        self.assert_http(401, lambda: self.password_login("first password"))
        old_credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=old_token)
        self.assert_http(401, lambda: get_current_user(old_credentials, self.db))
        new_token = self.password_login("second password")["access_token"]
        self.assertIsNotNone(get_current_user(
            HTTPAuthorizationCredentials(scheme="Bearer", credentials=new_token), self.db,
        ))

    def test_password_guess_limit_expires_without_blocking_sms_login(self):
        self.reset_password(self.send(), "first password")
        with patch.object(self.auth, "PASSWORD_PHONE_LIMIT", 2):
            self.assert_http(401, lambda: self.password_login("wrong password"))
            self.assert_http(401, lambda: self.password_login("wrong password"))
            self.assert_http(429, lambda: self.password_login("first password"))
            self.now += timedelta(seconds=60)
            self.assertIsNotNone(self.verify(self.send())["access_token"])
            self.now += timedelta(seconds=840)
            self.assertIsNotNone(self.password_login("first password")["access_token"])

    def register(self, code, nickname="甲语测试用户", password="registration password"):
        paths = app.openapi()["paths"]
        self.assertTrue("/api/v1/auth/register" in paths, "registration route is missing")
        self.assertIn("201", paths["/api/v1/auth/register"]["post"]["responses"])
        return self.auth.register(self.auth.RegistrationRequest(
            phone=self.phone, code=code, nickname=nickname, password=password,
        ), self.db)

    def test_registration_creates_a_named_account_and_accepts_its_password(self):
        code = self.send()
        wrong = "000000" if code != "000000" else "999999"
        self.assert_http(400, lambda: self.register(wrong))
        self.assertEqual(self.db.scalars(select(UserIdentity)).all(), [])
        self.assert_http(422, lambda: self.register(code, password="short"))
        result = self.register(code, nickname="  测试小甲  ")
        self.assertTrue(result["registered"])
        self.assertEqual(result["user"]["nickname"], "测试小甲")
        self.assert_http(400, lambda: self.verify(code))
        self.assertEqual(self.password_login("registration password")["user"]["id"], result["user"]["id"])

    def test_duplicate_registration_preserves_account_and_code_can_still_log_in(self):
        original = self.reset_password(self.send(), "original password")
        self.now += timedelta(seconds=60)
        code = self.send()
        self.assert_http(409, lambda: self.register(code, nickname="不能被覆盖"))
        sms_login = self.verify(code)
        self.assertFalse(sms_login["registered"])
        self.assertEqual(sms_login["user"]["id"], original["user"]["id"])
        self.assertEqual(sms_login["user"]["nickname"], original["user"]["nickname"])
        self.assert_http(401, lambda: self.password_login("registration password"))
        self.assertEqual(self.password_login("original password")["user"]["id"], original["user"]["id"])

    def test_signed_in_user_can_change_password_using_own_phone(self):
        paths = app.openapi()["paths"]
        self.assertTrue("/api/v1/auth/password/me/send" in paths, "account SMS route missing")
        result = self.verify(self.send())
        user = get_current_user(HTTPAuthorizationCredentials(
            scheme="Bearer", credentials=result["access_token"],
        ), self.db)
        self.now += timedelta(seconds=60)
        self.auth.send_my_password_code(self.request, user, self.db)
        payload = self.provider.call_args.kwargs["json"]
        self.assertEqual(payload["to"], self.phone)
        updated = self.auth.change_my_password(self.auth.MyPasswordRequest(
            code=payload["code"], password="my updated password",
        ), user, self.db)
        self.assertEqual(updated["user"]["id"], user.id)
        self.assertEqual(self.password_login("my updated password")["user"]["id"], user.id)
