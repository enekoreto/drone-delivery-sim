from dataclasses import dataclass, field

from app.config import Settings
from app.models import DeliveryRequest
from app.utils.battery import estimate_battery_usage_percent
from app.utils.geo import (
    CircularNoFlyZone,
    Coordinate,
    haversine_distance_m,
    is_valid_coordinate,
    route_intersects_no_fly_zone,
)


@dataclass
class MissionValidationResult:
    accepted: bool
    errors: list[str] = field(default_factory=list)
    estimated_distance_m: float = 0.0
    estimated_battery_usage_percent: float = 0.0


class MissionValidator:
    def __init__(self, settings: Settings, no_fly_zones: list[CircularNoFlyZone] | None = None) -> None:
        self.settings = settings
        self.no_fly_zones = no_fly_zones or [
            CircularNoFlyZone(
                center=Coordinate(settings.home_latitude + 0.004, settings.home_longitude + 0.004),
                radius_m=120.0,
                name="demo-school-zone",
            )
        ]

    def validate(self, request: DeliveryRequest) -> MissionValidationResult:
        errors: list[str] = []
        home = Coordinate(self.settings.home_latitude, self.settings.home_longitude)
        pickup = Coordinate(request.pickup_latitude, request.pickup_longitude)
        delivery = Coordinate(request.delivery_latitude, request.delivery_longitude)

        for label, coordinate in (("pickup", pickup), ("delivery", delivery)):
            if not is_valid_coordinate(coordinate.latitude, coordinate.longitude):
                errors.append(f"{label} coordinates are outside valid latitude/longitude bounds")

        if request.package_weight_kg > self.settings.max_payload_kg:
            errors.append(f"package weight exceeds max payload of {self.settings.max_payload_kg:.1f} kg")

        route_segments = [(home, pickup), (pickup, delivery), (delivery, home)]
        estimated_distance = sum(haversine_distance_m(start, end) for start, end in route_segments)
        estimated_battery = estimate_battery_usage_percent(estimated_distance, request.package_weight_kg)

        if estimated_distance > self.settings.max_route_distance_m:
            errors.append(f"estimated route distance {estimated_distance:.0f} m exceeds configured limit")

        allowed_usage = self.settings.max_battery_usage_percent - self.settings.return_home_reserve_percent
        if estimated_battery > allowed_usage:
            errors.append(
                f"estimated battery usage {estimated_battery:.1f}% exceeds allowed mission budget {allowed_usage:.1f}%"
            )

        for zone in self.no_fly_zones:
            for start, end in route_segments:
                if route_intersects_no_fly_zone(start, end, zone):
                    errors.append(f"route intersects no-fly zone: {zone.name}")
                    break

        return MissionValidationResult(
            accepted=not errors,
            errors=errors,
            estimated_distance_m=estimated_distance,
            estimated_battery_usage_percent=estimated_battery,
        )
