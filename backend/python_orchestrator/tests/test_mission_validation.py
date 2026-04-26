from app.config import Settings
from app.mission_validator import MissionValidator
from app.models import DeliveryRequest
from app.utils.geo import CircularNoFlyZone, Coordinate


def make_request(**overrides) -> DeliveryRequest:
    data = {
        "pickup_latitude": 47.398,
        "pickup_longitude": 8.546,
        "delivery_latitude": 47.399,
        "delivery_longitude": 8.547,
        "package_weight_kg": 1.0,
    }
    data.update(overrides)
    return DeliveryRequest(**data)


def test_accepts_safe_short_mission() -> None:
    validator = MissionValidator(Settings(), no_fly_zones=[])
    result = validator.validate(make_request())
    assert result.accepted
    assert result.errors == []


def test_rejects_overweight_payload() -> None:
    validator = MissionValidator(Settings(max_payload_kg=2.0), no_fly_zones=[])
    result = validator.validate(make_request(package_weight_kg=3.0))
    assert not result.accepted
    assert any("max payload" in error for error in result.errors)


def test_rejects_invalid_coordinates() -> None:
    validator = MissionValidator(Settings(), no_fly_zones=[])
    result = validator.validate(make_request(pickup_latitude=99.0))
    assert not result.accepted
    assert any("coordinates" in error for error in result.errors)


def test_rejects_no_fly_zone_intersection() -> None:
    zone = CircularNoFlyZone(center=Coordinate(47.3985, 8.5465), radius_m=200.0, name="test-zone")
    validator = MissionValidator(Settings(), no_fly_zones=[zone])
    result = validator.validate(make_request())
    assert not result.accepted
    assert any("test-zone" in error for error in result.errors)
