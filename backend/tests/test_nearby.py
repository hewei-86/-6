from unittest import TestCase
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.config import settings
from app.main import app


class NearbyTests(TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.area = {"kind": "area", "area": "深圳市南山区", "radius": 10000}
        self.location = {"kind": "device", "lng": 116.39, "lat": 39.9, "coord_type": "wgs84"}

    def with_amap(self, handler):
        key = patch.dict(vars(settings), {"amap_web_service_key": SecretStr("test-key")})
        key.start()
        self.addCleanup(key.stop)
        transport = httpx.MockTransport(handler)
        real_client = httpx.AsyncClient
        client = patch("httpx.AsyncClient", side_effect=lambda **kwargs: real_client(transport=transport, **kwargs))
        client.start()
        self.addCleanup(client.stop)

    def search(self, query):
        return self.client.post("/api/v1/nearby/salons", json=query)

    def test_browser_coordinates_are_converted_and_shops_are_sorted(self):
        def amap(request):
            if request.url.path == "/v3/assistant/coordinate/convert":
                return httpx.Response(200, json={"status": "1", "locations": "116.396,39.901"})
            self.assertEqual(request.url.params["location"], "116.396000,39.901000")
            self.assertEqual(request.url.params["keywords"], "美甲")
            self.assertEqual(request.url.params["radius"], "5000")
            return httpx.Response(200, json={"status": "1", "pois": [
                {"id": "shop-b", "name": "工作室 B", "distance": "853", "location": "116.4,39.9", "address": []},
                {"id": "shop-a", "name": "工作室 A", "distance": "0", "location": "116.396,39.901",
                 "address": "东大街 2 号", "business": {"tel": "010-12345678;010-12345679"}},
            ]})

        self.with_amap(amap)
        response = self.search(self.location)
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["center"], {"lng": 116.396, "lat": 39.901, "label": "当前位置"})
        self.assertEqual([shop["id"] for shop in result["salons"]], ["shop-a", "shop-b"])
        self.assertEqual(result["salons"][0]["tel"], "010-12345678")
        self.assertIsNone(result["salons"][0]["rating"])
        self.assertNotIn("test-key", response.text)

    def test_manual_area_uses_geocoded_center_and_can_return_no_shops(self):
        def amap(request):
            if request.url.path == "/v3/geocode/geo":
                self.assertEqual(request.url.params["address"], "深圳市南山区")
                return httpx.Response(200, json={"status": "1", "geocodes": [
                    {"location": "113.929,22.533", "formatted_address": "广东省深圳市南山区"},
                ]})
            self.assertEqual(request.url.params["location"], "113.929000,22.533000")
            self.assertEqual(request.url.params["radius"], "10000")
            return httpx.Response(200, json={"status": "1", "pois": []})

        self.with_amap(amap)
        response = self.search(self.area)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["center"]["label"], "广东省深圳市南山区")
        self.assertEqual(response.json()["salons"], [])

    def test_provider_error_is_not_reported_as_no_shops(self):
        self.with_amap(lambda request: httpx.Response(200, json={"status": "0", "info": "test-key"}))
        response = self.search({**self.location, "coord_type": "gcj02"})
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("test-key", response.text)

    def test_invalid_coordinates_are_rejected_before_search(self):
        response = self.search({**self.location, "lat": 135})
        self.assertEqual(response.status_code, 422)
