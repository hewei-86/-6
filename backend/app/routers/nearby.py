from __future__ import annotations

from math import asin, cos, isfinite, radians, sin, sqrt
from typing import Annotated, Literal

import httpx
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field, StringConstraints

from ..config import settings

router = APIRouter(prefix=f"{settings.api_prefix}/nearby", tags=["nearby"])
AMAP_ORIGIN = "https://restapi.amap.com"
Radius = Literal[5000, 10000]


class DeviceSearch(BaseModel):
    kind: Literal["device"]
    lng: float = Field(ge=-180, le=180)
    lat: float = Field(ge=-90, le=90)
    coord_type: Literal["wgs84", "gcj02"]
    radius: Radius = 5000


class AreaSearch(BaseModel):
    kind: Literal["area"]
    area: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=40)]
    radius: Radius = 5000


class SearchCenter(BaseModel):
    lng: float
    lat: float
    label: str


class NearbySalon(BaseModel):
    id: str
    name: str
    address: str
    area: str
    distance: int
    lng: float
    lat: float
    tel: str | None
    rating: float | None
    price: float | None


class NearbyResponse(BaseModel):
    center: SearchCenter
    radius: Radius
    salons: list[NearbySalon]


async def amap_get(client: httpx.AsyncClient, path: str, key: str, **params):
    try:
        response = await client.get(path, params={**params, "key": key})
        response.raise_for_status()
        data = response.json()
    except httpx.TimeoutException:
        raise HTTPException(504, "地图服务响应超时，请重试") from None
    except (httpx.HTTPError, ValueError):
        raise HTTPException(502, "地图服务暂不可用，请重试") from None
    if not isinstance(data, dict) or str(data.get("status")) != "1":
        raise HTTPException(502, "地图服务暂不可用，请重试")
    return data


def parse_point(value: object) -> tuple[float, float] | None:
    if not isinstance(value, str):
        return None
    try:
        lng, lat = map(float, value.split(","))
    except ValueError:
        return None
    if -180 <= lng <= 180 and -90 <= lat <= 90:
        return lng, lat
    return None


def coord_param(lng: float, lat: float) -> str:
    return f"{lng:.6f},{lat:.6f}"


def text_field(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def number_field(value: object) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if isfinite(number) and number >= 0 else None


def distance_meters(center: SearchCenter, lng: float, lat: float) -> float:
    half_lat = radians(lat - center.lat) / 2
    half_lng = radians(lng - center.lng) / 2
    arc = sin(half_lat) ** 2 + cos(radians(center.lat)) * cos(radians(lat)) * sin(half_lng) ** 2
    return 12_742_000 * asin(sqrt(min(1, arc)))


async def find_center(client: httpx.AsyncClient, key: str, query: DeviceSearch | AreaSearch) -> SearchCenter:
    if isinstance(query, AreaSearch):
        geocode = await amap_get(client, "/v3/geocode/geo", key, address=query.area)
        for entry in geocode.get("geocodes") or []:
            if not isinstance(entry, dict):
                continue
            point = parse_point(entry.get("location"))
            if point is not None:
                return SearchCenter(lng=point[0], lat=point[1], label=text_field(entry.get("formatted_address")) or query.area)
        raise HTTPException(404, "未找到该区域，请输入城市和区县，例如深圳市南山区")
    if query.coord_type == "gcj02":
        return SearchCenter(lng=query.lng, lat=query.lat, label="当前位置")
    result = await amap_get(
        client, "/v3/assistant/coordinate/convert", key,
        locations=coord_param(query.lng, query.lat), coordsys="gps",
    )
    point = parse_point(result.get("locations"))
    if point is None:
        raise HTTPException(502, "暂时无法转换定位坐标，请重试")
    return SearchCenter(lng=point[0], lat=point[1], label="当前位置")


def format_salon(poi: dict, center: SearchCenter) -> NearbySalon | None:
    poi_id = text_field(poi.get("id"))
    name = text_field(poi.get("name"))
    point = parse_point(poi.get("location"))
    if not poi_id or not name or point is None:
        return None
    lng, lat = point
    distance = number_field(poi.get("distance"))
    business = poi.get("business")
    if not isinstance(business, dict):
        business = {}
    tel = text_field(business.get("tel")) or text_field(poi.get("tel"))
    rating = number_field(business.get("rating"))
    price = number_field(business.get("cost"))
    return NearbySalon(
        id=poi_id, name=name, lng=lng, lat=lat,
        address=text_field(poi.get("address")),
        area=text_field(poi.get("adname")) or text_field(poi.get("cityname")),
        distance=round(distance if distance is not None else distance_meters(center, lng, lat)),
        tel=tel.split(";", 1)[0].strip() or None,
        rating=rating if rating and rating <= 5 else None,
        price=price if price else None,
    )


@router.post("/salons", response_model=NearbyResponse)
async def nearby_salons(query: Annotated[DeviceSearch | AreaSearch, Field(discriminator="kind")], response: Response):
    key = settings.amap_web_service_key.get_secret_value().strip()
    if not key:
        raise HTTPException(503, "附近门店查询暂未配置")
    response.headers["Cache-Control"] = "no-store"
    async with httpx.AsyncClient(base_url=AMAP_ORIGIN, timeout=6.0) as client:
        center = await find_center(client, key, query)
        result = await amap_get(
            client, "/v5/place/around", key, keywords="美甲",
            location=coord_param(center.lng, center.lat), radius=query.radius,
            page_size=25, show_fields="business",
        )
    # Amap only guarantees distance sorting with POI types. Sort the returned candidates locally.
    shops: dict[str, NearbySalon] = {}
    for poi in result.get("pois") or []:
        if isinstance(poi, dict) and (salon := format_salon(poi, center)) and salon.distance <= query.radius:
            shops.setdefault(salon.id, salon)
    return NearbyResponse(center=center, radius=query.radius, salons=sorted(shops.values(), key=lambda shop: shop.distance))
