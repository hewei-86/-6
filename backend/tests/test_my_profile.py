from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app import schemas
from app.config import settings
from app.db import Base
from app.main import app
from app.models import Post, User, UserIdentity
from app.routers import user


class MyProfileTests(TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://")
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine)
        self.addCleanup(self.db.close)
        self.account = User(nickname="Before", handle="@before")
        self.other = User(nickname="Other", handle="@other")
        self.db.add_all([self.account, self.other])
        self.db.flush()
        self.db.add(UserIdentity(user_id=self.account.id, provider="phone", openid="13800001234"))
        self.db.commit()

    def test_profile_edit_is_public_but_phone_is_private(self):
        self.assertTrue("put" in app.openapi()["paths"]["/api/v1/users/me"], "profile edit route missing")
        png = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a94QAAAAASUVORK5CYII="
        with TemporaryDirectory() as media, patch.object(settings, "media_root", media):
            with self.assertRaises(HTTPException):
                user.update_me(schemas.ProfileUpdateRequest(nickname="Invalid", bio="", avatar_data="data:image/png;base64,YQ=="), self.account, self.db)
            saved = user.update_me(schemas.ProfileUpdateRequest(nickname="  New name  ", bio="Nail art", avatar_data=png), self.account, self.db)
        self.assertEqual(saved["phone_masked"], "138****1234")
        self.assertFalse(saved["has_password"])
        profile = user.public_user(self.account.id, self.db, self.other)["user"]
        self.assertEqual(profile["nickname"], "New name")
        self.assertEqual(profile["bio"], "Nail art")
        self.assertIn("/media/avatars/", profile["avatar_url"])
        self.assertNotIn("phone_masked", profile)
        self.assertEqual(self.other.nickname, "Other")

    def test_look_retries_are_isolated_and_list_links_to_published_post(self):
        payload = schemas.LookCreateRequest(name="Design", client_key="saved-test-123")
        first = user.create_look(payload, self.account, self.db)
        retry = user.create_look(payload, self.account, self.db)
        self.assertEqual(retry["id"], first["id"])
        self.assertTrue(retry["reused"])
        other = user.create_look(payload, self.other, self.db)
        self.assertNotEqual(first["id"], other["id"])
        post = Post(user_id=self.account.id, look_id=first["id"], title="Public design")
        self.db.add(post)
        self.db.commit()
        results = user.list_looks(self.account, self.db)["looks"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["published_post_id"], post.id)
        self.assertEqual(results[0]["client_key"], payload.client_key)
        user.delete_look(first["id"], self.account, self.db)
        user.delete_look(first["id"], self.account, self.db)
        self.assertEqual(user.list_looks(self.account, self.db)["looks"], [])
        self.assertIsNotNone(self.db.get(Post, post.id))
        with self.assertRaises(HTTPException) as failure:
            user.create_look(payload, self.account, self.db)
        self.assertEqual(failure.exception.status_code, 410)
