from __future__ import annotations

import math
from dataclasses import dataclass

EARTH_RADIUS_M = 6_371_000.0


@dataclass(frozen=True)
class Coordinate:
    latitude: float
    longitude: float


@dataclass(frozen=True)
class CircularNoFlyZone:
    center: Coordinate
    radius_m: float
    name: str = "restricted-area"


def is_valid_coordinate(latitude: float, longitude: float) -> bool:
    return -90.0 <= latitude <= 90.0 and -180.0 <= longitude <= 180.0


def haversine_distance_m(a: Coordinate, b: Coordinate) -> float:
    lat1 = math.radians(a.latitude)
    lat2 = math.radians(b.latitude)
    dlat = math.radians(b.latitude - a.latitude)
    dlon = math.radians(b.longitude - a.longitude)

    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


def interpolate(a: Coordinate, b: Coordinate, fraction: float) -> Coordinate:
    clamped = max(0.0, min(1.0, fraction))
    return Coordinate(
        latitude=a.latitude + (b.latitude - a.latitude) * clamped,
        longitude=a.longitude + (b.longitude - a.longitude) * clamped,
    )


def route_intersects_no_fly_zone(
    start: Coordinate,
    end: Coordinate,
    zone: CircularNoFlyZone,
    samples: int = 40,
) -> bool:
    for step in range(samples + 1):
        point = interpolate(start, end, step / samples)
        if haversine_distance_m(point, zone.center) <= zone.radius_m:
            return True
    return False
