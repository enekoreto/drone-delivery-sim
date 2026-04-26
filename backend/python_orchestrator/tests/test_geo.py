from app.utils.geo import CircularNoFlyZone, Coordinate, haversine_distance_m, is_valid_coordinate, route_intersects_no_fly_zone


def test_valid_coordinate_bounds() -> None:
    assert is_valid_coordinate(47.0, 8.0)
    assert not is_valid_coordinate(91.0, 8.0)
    assert not is_valid_coordinate(47.0, 181.0)


def test_haversine_distance_is_reasonable() -> None:
    zurich_a = Coordinate(47.397742, 8.545594)
    zurich_b = Coordinate(47.398742, 8.545594)
    assert 100.0 < haversine_distance_m(zurich_a, zurich_b) < 120.0


def test_route_intersects_no_fly_zone() -> None:
    start = Coordinate(47.0, 8.0)
    end = Coordinate(47.01, 8.0)
    zone = CircularNoFlyZone(center=Coordinate(47.005, 8.0), radius_m=80.0)
    assert route_intersects_no_fly_zone(start, end, zone)
