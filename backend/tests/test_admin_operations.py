from datetime import UTC, datetime, timedelta, timezone
from unittest import TestCase

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.db import Base, get_db
from app.models import AdminUser, Color, Comment, Look, Post, Report, TryonJob, User
from app.routers import admin, user
from app.security import create_access_token
from app.seed import seed_colors


class AdminOperationsTests(TestCase):
    def setUp(self):
        engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        self.db = Session(engine, expire_on_commit=False)
        self.addCleanup(self.db.close)
        self.person = User(nickname="测试用户", handle="@review")
        self.operator = AdminUser(username="review-admin", password_hash="unused", display_name="测试管理员")
        self.db.add_all([self.person, self.operator])
        self.db.flush()
        self.look = Look(user_id=self.person.id, name="测试款")
        self.db.add(self.look)
        self.db.commit()
        app = FastAPI()
        app.include_router(admin.router)
        app.include_router(user.router)
        app.dependency_overrides[get_db] = lambda: self.db
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        token = create_access_token(self.operator.id, "admin")
        self.headers = {"Authorization": f"Bearer {token}"}

    def test_report_opens_original_and_atomically_hides_comment(self):
        post = Post(user_id=self.person.id, look_id=self.look.id, title="原帖",
                    caption="正文", images=["/media/review.png"])
        self.db.add(post)
        self.db.flush()
        comment = Comment(user_id=self.person.id, post_id=post.id, content="被举报的评论")
        self.db.add(comment)
        self.db.flush()
        self.db.add_all([Report(reporter_user_id=self.person.id, target_type="comment",
                                target_id=comment.id, reason="测试") for _ in range(31)])
        self.db.commit()
        base = f"{settings.api_prefix}/admin/reports"
        response = self.client.get(f"{base}?status=pending&limit=30&offset=30", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        page = response.json()
        self.assertEqual(page["total"], 31)
        report_id = page["reports"][0]["id"]
        detail = self.client.get(f"{base}/{report_id}", headers=self.headers).json()
        self.assertEqual(detail["comment"]["content"], comment.content)
        self.assertEqual(detail["post"]["images"], ["/media/review.png"])
        result = self.client.patch(f"{base}/{report_id}", headers=self.headers,
                                   json={"status": "resolved", "hide_target": True, "note": "已核查"})
        self.assertEqual(result.status_code, 200, result.text)
        detail = self.client.get(f"{base}/{report_id}", headers=self.headers).json()
        self.assertEqual(detail["comment"]["status"], "hidden")
        self.assertEqual(detail["post"]["status"], "published")
        self.assertEqual(detail["note"], "已核查")
        result = self.client.patch(f"{base}/{report_id}", headers=self.headers, json={"status": "rejected"})
        self.assertEqual(result.status_code, 409)

    def test_new_color_can_be_unmarked_and_is_not_reset_by_seed(self):
        seed_colors(self.db)
        self.db.commit()
        row = self.db.query(Color).filter_by(code="AY-D25").one()
        self.assertTrue(row.is_new)
        response = self.client.patch(f"{settings.api_prefix}/admin/colors/{row.id}", headers=self.headers,
                                     json={"is_new": False})
        self.assertEqual(response.status_code, 200)
        seed_colors(self.db)
        self.db.commit()
        public = self.client.get(f"{settings.api_prefix}/colors").json()["colors"]
        self.assertFalse(next(color for color in public if color["code"] == row.code)["is_new"])

    def test_overview_buckets_jobs_by_beijing_submission_day(self):
        now = datetime.now(timezone(timedelta(hours=8)))
        start = now.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(UTC).replace(tzinfo=None)
        self.db.add_all([
            TryonJob(user_id=self.person.id, status=status, created_at=start + timedelta(minutes=minutes))
            for status, minutes in [("failed", -1), ("succeeded", 0), ("failed", 1), ("pending", 2)]
        ])
        self.db.commit()
        stats = self.client.get(f"{settings.api_prefix}/admin/overview", headers=self.headers).json()["stats"]
        self.assertEqual(stats["generations_today"], 3)
        self.assertEqual(stats["generations_succeeded_today"], 1)
        self.assertEqual(stats["generations_failed_today"], 1)
