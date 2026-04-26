from app.utils.battery import estimate_battery_usage_percent, has_sufficient_battery


def test_battery_estimate_increases_with_weight() -> None:
    light = estimate_battery_usage_percent(1000, 0.5)
    heavy = estimate_battery_usage_percent(1000, 2.0)
    assert heavy > light


def test_battery_reserve_check() -> None:
    assert has_sufficient_battery(100.0, 50.0, 20.0)
    assert not has_sufficient_battery(60.0, 50.0, 20.0)
