import base64
import json
from io import BytesIO
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import httpx
from fastapi import BackgroundTasks
from PIL import Image, ImageDraw
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import ai_tryon_service as service
from app.config import settings
from app.db import Base
from app.models import TryonDiagnostics, TryonJob, User
from app.routers.ai_tryon import create_ai_tryon_job, download_ai_tryon_result, save_ai_tryon_result
from app.schemas import AiTryonCreateRequest


class AiTryonFittingTests(TestCase):
    def test_output_size_follows_landscape_source(self):
        self.assertTrue(hasattr(service, "_fitting_size"), "Try-on must derive the output size from the hand photo")
        width, height = map(int, service._fitting_size((1440, 810)).split("x"))
        self.assertAlmostEqual(width / height, 16 / 9, delta=.01)
        self.assertGreaterEqual(width * height, 921_600)

    def test_two_photo_job_retries_an_obvious_change_and_saves_the_aligned_retry(self):
        self.check_tryon(retry_is_aligned=True)

    def test_two_photo_job_refunds_the_quota_if_both_results_change_the_composition(self):
        self.check_tryon(retry_is_aligned=False)

    def check_tryon(self, retry_is_aligned):
        hand_color = (170, 132, 110)
        polish = (50, 86, 164)
        picture = Image.new("RGB", (160, 120), hand_color)
        ImageDraw.Draw(picture).rectangle((10, 10, 35, 30), fill=(102, 72, 65))
        hand_image = picture.copy()
        width_requested = []
        prompts = []

        def png_bytes(image):
            with BytesIO() as buffer:
                image.save(buffer, format="PNG")
                return buffer.getvalue()

        data_url = "data:image/png;base64," + base64.b64encode(png_bytes(picture)).decode()
        response_url = "https://fitting-test.invalid/output.png"
        client = httpx.Client

        def provider(request):
            if request.method == "POST":
                payload = json.loads(request.content)
                width, height = map(int, payload["size"].split("x"))
                width_requested.append(width / height)
                prompts.append(payload["prompt"])
                if len(prompts) == 2 and retry_is_aligned:
                    result = hand_image.resize((width, height))
                    ImageDraw.Draw(result).rectangle(
                        (.43 * width, .41 * height, .57 * width, .49 * height), fill=polish
                    )
                else:
                    result = Image.new("RGB", (width, height), "black")
                provider.image = png_bytes(result)
                return httpx.Response(200, json={"data": [{"url": response_url}]})
            self.assertEqual(str(request.url), response_url)
            return httpx.Response(200, content=provider.image, headers={"Content-Type": "image/png"})

        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        sessions = sessionmaker(bind=engine)
        with TemporaryDirectory() as folder, sessions() as db, (
            patch.dict(vars(settings), {"media_root": folder, "jimeng_api_key": "fixture-key"})
        ), patch.object(service, "SessionLocal", sessions), patch.object(
            service.httpx, "Client",
            side_effect=lambda **options: client(transport=httpx.MockTransport(provider), **options),
        ):
            user = User(nickname="Tester", handle="@test", generation_quota=2)
            db.add(user)
            db.commit()
            job_id = create_ai_tryon_job(
                AiTryonCreateRequest(hand_image=data_url, reference_image=data_url),
                BackgroundTasks(), user, db,
            )["id"]
            service.run_ai_tryon_job(job_id)
            db.expire_all()
            job = db.get(TryonJob, job_id)
            details = db.get(TryonDiagnostics, job_id)
            self.assertEqual(details.attempts, 2)
            self.assertEqual(details.quota_source, "free")
            self.assertIsNotNone(job.started_at)
            self.assertEqual(len(prompts), 2)
            self.assertNotEqual(prompts[0], prompts[1])
            for ratio in width_requested:
                self.assertAlmostEqual(ratio, 4 / 3, delta=.01)
            if not retry_is_aligned:
                self.assertEqual(job.status, "failed")
                self.assertEqual(details.failure_code, "framing_mismatch")
                self.assertIsNotNone(details.refunded_at)
                self.assertIsNone(job.result_asset_url)
                self.assertEqual(user.generation_quota, 2)
                return

            self.assertEqual(job.status, "succeeded")
            self.assertIsNone(details.refunded_at)
            self.assertEqual(user.generation_quota, 1)
            downloaded = download_ai_tryon_result(job_id, True, user, db)
            self.assertEqual(downloaded.media_type, "image/png")
            with Image.open(downloaded.path) as result:
                self.assertEqual(result.getpixel((result.width // 2, round(result.height * .45))), polish)
            saved = save_ai_tryon_result(job_id, user, db)
            self.assertTrue(saved["cover_url"].endswith(".png"))
