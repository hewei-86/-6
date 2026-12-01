from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase
from unittest.mock import patch

from fastapi import BackgroundTasks, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import settings
from app.db import Base
from app.models import TryonJob, User
from app.schemas import AiTryonCreateRequest


class MembershipTests(TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.engine = create_engine(f"sqlite:///{Path(scratch.name) / 'membership.db'}")
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine, expire_on_commit=False)
        self.addCleanup(self.db.close)
        self.user = User(nickname="Tester", handle="@test")
        self.other = User(nickname="Other", handle="@other")
        self.db.add_all([self.user, self.other])
        self.db.commit()

    def modules(self):
        from app import membership_service as service
        from app.routers import membership as router

        return service, router

    def enable_simulation(self):
        return patch.dict(vars(settings), {"environment": "development", "allow_simulated_membership_payment": True})

    def test_payment_is_account_scoped_idempotent_and_grants_30_days(self):
        service, router = self.modules()
        now = datetime(2026, 12, 1, 12)
        with self.enable_simulation(), patch.object(service, "utcnow", return_value=now), patch.object(router, "utcnow", return_value=now):
            order = router.create_order(self.user, self.db)
            self.assertEqual(router.create_order(self.user, self.db)["id"], order["id"])
            with self.assertRaises(HTTPException) as foreign:
                router.simulate_payment(order["id"], self.other, self.db)
            self.assertEqual(foreign.exception.status_code, 404)
            self.db.rollback()
            paid = router.simulate_payment(order["id"], self.user, self.db)
            self.assertEqual(router.simulate_payment(order["id"], self.user, self.db), paid)
            self.assertEqual(paid["price_cents"], 1290)
            self.assertEqual(paid["expires_at"], "2026-12-31T12:00:00Z")
            self.assertEqual(router.get_membership(self.user, self.db)["remaining_quota"], 23)
            with self.assertRaises(HTTPException) as active:
                router.create_order(self.user, self.db)
            self.assertEqual(active.exception.status_code, 409)

    def test_simulation_is_disabled_in_production_even_with_flag(self):
        service, router = self.modules()
        with self.enable_simulation():
            order = router.create_order(self.user, self.db)
            router.simulate_payment(order["id"], self.user, self.db)
        with patch.dict(vars(settings), {"environment": "production", "allow_simulated_membership_payment": True}):
            membership = router.get_membership(self.user, self.db)
            self.assertFalse(membership["simulation_enabled"])
            self.assertFalse(membership["active"])
            self.assertEqual(membership["orders"], [])
            self.assertEqual(service.remaining_tryons(self.db, self.user), 3)
            with self.assertRaises(HTTPException) as blocked:
                router.create_order(self.user, self.db)
            self.assertEqual(blocked.exception.status_code, 404)

    def test_tryon_uses_member_balance_and_refund_does_not_credit_a_renewal(self):
        service, router = self.modules()
        from app.routers.ai_tryon import create_ai_tryon_job

        now = datetime(2026, 12, 1, 12)
        payload = AiTryonCreateRequest(hand_image="x" * 100, reference_image="x" * 100, shape="almond")
        with self.enable_simulation(), patch.object(service, "utcnow", return_value=now), patch.object(router, "utcnow", return_value=now):
            order = router.create_order(self.user, self.db)
            router.simulate_payment(order["id"], self.user, self.db)
            with patch.object(settings, "jimeng_api_key", "test"), patch(
                "app.routers.ai_tryon.save_input_image", return_value=("/media/test.png", b"test", "image/png"),
            ):
                first = create_ai_tryon_job(payload, BackgroundTasks(), self.user, self.db)
                second = create_ai_tryon_job(payload, BackgroundTasks(), self.user, self.db)
            self.assertEqual(second["remaining_quota"], 21)
            self.assertEqual(router.get_membership(self.user, self.db)["free_remaining"], 3)
            service.refund_tryon_quota(self.db, self.db.get(TryonJob, first["id"]))
            service.refund_tryon_quota(self.db, self.db.get(TryonJob, first["id"]))
            self.db.commit()
            self.assertEqual(router.get_membership(self.user, self.db)["member_remaining"], 19)
        later = now + timedelta(days=30)
        with self.enable_simulation(), patch.object(service, "utcnow", return_value=later), patch.object(router, "utcnow", return_value=later):
            self.assertEqual(router.get_membership(self.user, self.db)["remaining_quota"], 3)
            new_order = router.create_order(self.user, self.db)
            router.simulate_payment(new_order["id"], self.user, self.db)
            service.refund_tryon_quota(self.db, self.db.get(TryonJob, second["id"]))
            self.db.commit()
            self.assertEqual(router.get_membership(self.user, self.db)["member_remaining"], 20)
            self.assertEqual(router.get_membership(self.user, self.db)["free_remaining"], 3)

    def test_existing_free_quota_and_concurrent_last_try(self):
        service, _ = self.modules()
        self.user.generation_quota = 1
        user_id = self.user.id
        self.db.commit()
        rendezvous = Barrier(2)

        def consume():
            with Session(self.engine) as db:
                user = db.get(User, user_id)
                rendezvous.wait(timeout=4)
                try:
                    job = TryonJob(user_id=user_id)
                    service.charge_tryon_quota(db, user, job)
                    db.commit()
                    return job.id
                except HTTPException as exc:
                    self.assertEqual(exc.status_code, 429)
                    return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(consume) for _ in range(2)]
            charged = [job.result() for job in jobs]
        self.assertEqual(sum(job is not None for job in charged), 1)
        self.db.expire_all()
        self.assertEqual(self.user.generation_quota, 0)
        job = self.db.get(TryonJob, next(job for job in charged if job is not None))
        service.refund_tryon_quota(self.db, job)
        service.refund_tryon_quota(self.db, job)
        self.db.commit()
        self.assertEqual(self.user.generation_quota, 1)
