import base64
import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import httpx
from fastapi import BackgroundTasks
from PIL import Image
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import ai_tryon_service
from app.config import settings
from app.db import Base
from app.models import TryonJob, User
from app.nail_materials import nail_texture
from app.routers.ai_tryon import create_ai_tryon_job
from app.schemas import AiTryonCreateRequest
from app.tryon_design import render_design_reference


def nail(hex_color, **details):
    return {"color": {"hex": hex_color}, "finish": "matte", **details}


class SavedDesignTryonTests(TestCase):
    snapshot = {
        "shape": "almond",
        "nails": {
            "left": [nail("#123456") for _ in range(5)],
            "right": [
                nail("#AA0022"),
                nail("#227744"),
                nail("#2255DD"),
                nail("#AA22AA", ornaments=[{"kind": "bow", "x": 50, "y": 35, "size": 30, "angle": 0}]),
                nail("#EEDDEE"),
            ],
        },
    }

    def test_saved_design_accepts_only_the_single_hand_photo(self):
        request = AiTryonCreateRequest(hand_image="x" * 100, design_hand="right", look_snapshot=self.snapshot)
        self.assertIsNone(request.reference_image)
        self.assertEqual(request.design_hand, "right")

    def test_requires_one_reference_source(self):
        with self.assertRaises(ValidationError):
            AiTryonCreateRequest(hand_image="x" * 100)
        with self.assertRaises(ValidationError):
            AiTryonCreateRequest(hand_image="x" * 100, reference_image="y" * 100, design_hand="right")

    def test_reference_and_description_use_the_selected_hands_order(self):
        data, instructions = render_design_reference(self.snapshot, "right", "almond")
        with Image.open(BytesIO(data)) as image:
            self.assertEqual(image.format, "PNG")
            self.assertGreater(image.width, image.height)
            samples = [image.getpixel((x, 165)) for x in (104, 280, 456, 632, 808)]
            self.assertEqual(len(set(samples)), 5)
        self.assertIn("拇指 #AA0022", instructions)
        self.assertIn("食指 #227744", instructions)
        self.assertIn("中指 #2255DD", instructions)
        self.assertIn("无名指 #AA22AA", instructions)
        self.assertIn("蝴蝶结", instructions)
        self.assertIn("小指 #EEDDEE", instructions)
        self.assertIn("杏仁", instructions)
        self.assertNotIn("#123456", instructions)

    def test_old_or_malformed_snapshot_has_a_clear_error(self):
        with self.assertRaisesRegex(ValueError, "五片"):
            render_design_reference({"nails": {"right": [nail("#123456")]}}, "right", "almond")

    def test_material_texture_and_name_are_included_in_tryon_reference(self):
        alpha = nail_texture("shell-flakes").getchannel("A")
        histogram = alpha.histogram()
        pixels = alpha.width * alpha.height
        self.assertGreater(sum(histogram[:64]), pixels * .3)
        self.assertGreater(sum(histogram[140:]), pixels * .2)
        source = {"color": {"hex": "#DAB4AC"}, "finish": "gloss"}
        nails = {"nails": {"left": [source, source, source, source, source]}}
        plain, _ = render_design_reference(nails, "left", "almond")
        nails["nails"]["left"][0] = {**source, "material": "shell-flakes"}
        textured, instructions = render_design_reference(nails, "left", "almond")
        self.assertNotEqual(textured, plain)
        self.assertIn("裸粉碎贝母", instructions)
        nails["nails"]["left"][0] = {**source, "material": "unknown"}
        self.assertEqual(render_design_reference(nails, "left", "almond")[0], plain)

    def test_fixed_nail_uses_its_photo_and_name_in_the_saved_design_reference(self):
        base = nail("#A84E48")
        snapshot = {"nails": {"left": [base, base, base, base, base]}}
        plain, _ = render_design_reference(snapshot, "left", "almond")
        snapshot["nails"]["left"][0] = {**base, "fixedStyle": "ice-crystal"}
        styled, description = render_design_reference(snapshot, "left", "almond")
        self.assertIn("1号拇指 固定款式冰晶银蓝镶钻", description)
        asset = Path(__file__).resolve().parents[1] / "app" / "assets" / "fixed-nail-styles" / "ice-crystal.png"
        with Image.open(asset) as source:
            photo = source.convert("RGBA").transpose(Image.Transpose.ROTATE_180)
        expected = Image.new("RGB", photo.size, "#F8F3EA")
        expected.paste(photo, (0, 0), photo)
        with Image.open(BytesIO(plain)) as before, Image.open(BytesIO(styled)) as after:
            self.assertNotEqual(before.getpixel((104, 165)), after.getpixel((104, 165)))
            self.assertEqual(before.getpixel((280, 165)), after.getpixel((280, 165)))
            left = 104 - photo.width // 2
            self.assertEqual(after.crop((left, 44, left + photo.width, 44 + photo.height)).tobytes(), expected.tobytes())
        snapshot["nails"]["left"][0] = {**base, "fixedStyle": "../unknown"}
        self.assertEqual(plain, render_design_reference(snapshot, "left", "almond")[0])

    def test_one_uploaded_photo_becomes_two_ordered_images_in_the_provider_request(self):
        with BytesIO() as buffer:
            Image.new("RGB", (144, 180), "#D2BEAB").save(buffer, format="PNG")
            original = buffer.getvalue()
        hand_image = "data:image/png;base64," + base64.b64encode(original).decode()
        generated_url = "https://fitting-test.invalid/saved-design.png"
        sent = []
        client = httpx.Client

        def provider(request):
            if request.method == "POST":
                sent.append(json.loads(request.content))
                return httpx.Response(200, json={"data": [{"url": generated_url}]})
            return httpx.Response(200, content=original, headers={"Content-Type": "image/png"})

        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        sessions = sessionmaker(bind=engine)
        with (
            TemporaryDirectory() as folder,
            sessions() as db,
            patch.dict(vars(settings), {"media_root": folder, "jimeng_api_key": "fixture-key"}),
            patch.object(ai_tryon_service, "SessionLocal", sessions),
            patch.object(ai_tryon_service.httpx, "Client",
                         side_effect=lambda **options: client(transport=httpx.MockTransport(provider), **options)),
        ):
            account = User(nickname="Tester", handle="@design", generation_quota=1)
            db.add(account)
            db.commit()
            reply = create_ai_tryon_job(AiTryonCreateRequest(
                hand_image=hand_image, design_hand="right", look_snapshot=self.snapshot,
            ), BackgroundTasks(), account, db)
            ai_tryon_service.run_ai_tryon_job(reply["id"])
            db.expire_all()
            self.assertEqual(db.get(TryonJob, reply["id"]).status, "succeeded")
            self.assertEqual(len(sent), 1)
            first, second = sent[0]["image"]
            self.assertEqual(first, hand_image)
            with Image.open(BytesIO(base64.b64decode(second.split(",", 1)[1]))) as image:
                self.assertEqual(image.size, (912, 328))
            self.assertIn("4号无名指 #AA22AA", sent[0]["prompt"])
            self.assertIn("蝴蝶结", sent[0]["prompt"])
            self.assertNotIn("#123456", sent[0]["prompt"])
