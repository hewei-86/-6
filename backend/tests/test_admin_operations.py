from datetime import UTC, datetime, timedelta, timezone
from unittest import TestCase

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.db import Base, get_db
from app.models import AdminUser, AuditLog, Color, Comment, Look, Post, Report, TryonJob, User, UserIdentity
from app.routers import admin, ai_tryon, user
from app.salon_models import Merchant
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
        app.include_router(ai_tryon.router)
        app.dependency_overrides[get_db] = lambda: self.db
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        token = create_access_token(self.operator.id, "admin")
        self.headers = {"Authorization": f"Bearer {token}"}

    def test_user_phone_is_masked_until_admin_reveals_it(self):
        phone = "13800138000"
        self.db.add(UserIdentity(user_id=self.person.id, provider="phone", openid=phone))
        self.db.commit()
        prefix = f"{settings.api_prefix}/admin/users"
        listing = self.client.get(prefix, headers=self.headers)
        self.assertEqual(listing.json()["users"][0]["phone_masked"], "138****8000")
        self.assertNotIn(phone, listing.text)
        lookup = self.client.post(f"{prefix}/phone-lookup", headers=self.headers, json={"phone": phone})
        self.assertEqual(lookup.json()["users"][0]["id"], self.person.id)
        self.assertNotIn(phone, lookup.text)
        reveal = f"{prefix}/{self.person.id}/phone"
        ordinary_headers = {"Authorization": f"Bearer {create_access_token(self.person.id, 'user', auth_method='phone')}"}
        self.assertEqual(self.client.post(reveal, headers=ordinary_headers).status_code, 403)
        revealed = self.client.post(reveal, headers=self.headers)
        self.assertEqual(revealed.json()["phone"], phone)
        self.assertEqual(revealed.headers["cache-control"], "no-store")
        entry = self.db.query(AuditLog).filter_by(action="user.phone_view").one()
        self.assertEqual(entry.target_id, str(self.person.id))
        self.assertNotIn(phone, str((entry.before_json, entry.after_json)))

    def test_tryon_queue_returns_only_operational_data(self):
        submitted = datetime.now(UTC).replace(tzinfo=None)
        job = TryonJob(
            user_id=self.person.id, provider="jimeng", status="failed",
            hand_asset_url="/media/private-hand.png", result_asset_url="/media/private-result.png",
            error_message="upstream message with https://private.invalid/", created_at=submitted,
            started_at=submitted + timedelta(seconds=2), finished_at=submitted + timedelta(seconds=12),
        )
        self.db.add(job)
        self.db.commit()
        endpoint = f"{settings.api_prefix}/admin/tryon-jobs"
        response = self.client.get(endpoint, params={"user_id": self.person.id, "status": "failed"}, headers=self.headers)
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()["jobs"][0]
        self.assertEqual(result["id"], job.id)
        self.assertEqual(result["duration_seconds"], 10)
        self.assertEqual(result["quota_state"], "unknown")
        self.assertIsNone(result["attempts"])
        self.assertNotIn("private", response.text)

    def test_tryon_feedback_is_owner_only_and_visible_to_admin_without_assets(self):
        another = User(nickname="其他用户", handle="@another")
        self.db.add(another)
        job = TryonJob(user_id=self.person.id, provider="jimeng", status="succeeded", result_asset_url="/media/private.png")
        self.db.add(job)
        self.db.commit()
        endpoint = f"/api/v1/ai-tryon/jobs/{job.id}/feedback"
        owner = {"Authorization": f"Bearer {create_access_token(self.person.id, 'user', auth_method='phone')}"}
        outsider = {"Authorization": f"Bearer {create_access_token(another.id, 'user', auth_method='phone')}"}
        payload = {"reason": "hand_changed"}
        self.assertEqual(self.client.post(endpoint, json=payload, headers=outsider).status_code, 404)
        self.assertEqual(self.client.post(endpoint, json=payload, headers=owner).json(), payload)
        self.assertEqual(self.client.post(endpoint, json={"reason": "other"}, headers=owner).json(), payload)
        result = self.client.get(f"{settings.api_prefix}/admin/tryon-jobs?feedback_only=true", headers=self.headers)
        self.assertEqual(result.json()["jobs"][0]["feedback"]["reason"], "hand_changed")
        self.assertNotIn("private.png", result.text)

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

    def test_overview_counts_pending_merchants_and_reports_queue_starts_with_oldest(self):
        self.db.add(Merchant(owner_id=self.person.id, name="待审核门店", kind="store", area="杭州"))
        now = datetime.now(UTC).replace(tzinfo=None)
        later = Report(reporter_user_id=self.person.id, target_type="post", target_id=1, reason="新举报", created_at=now)
        earlier = Report(reporter_user_id=self.person.id, target_type="post", target_id=2, reason="旧举报",
                         created_at=now - timedelta(days=1))
        self.db.add_all([later, earlier])
        self.db.commit()
        prefix = f"{settings.api_prefix}/admin"
        stats = self.client.get(f"{prefix}/overview", headers=self.headers).json()["stats"]
        self.assertEqual(stats["pending_merchants"], 1)
        self.assertEqual(stats["pending_reports"], 2)
        queue = self.client.get(f"{prefix}/reports?status=pending&limit=1", headers=self.headers).json()
        self.assertEqual(queue["reports"][0]["id"], earlier.id)
