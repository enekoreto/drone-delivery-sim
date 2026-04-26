BASE_PERCENT_PER_KM = 4.5
PAYLOAD_PERCENT_PER_KM_PER_KG = 1.1
TAKEOFF_LANDING_OVERHEAD_PERCENT = 6.0


def estimate_battery_usage_percent(distance_m: float, package_weight_kg: float) -> float:
    distance_km = max(distance_m, 0.0) / 1000.0
    cruise_usage = distance_km * (BASE_PERCENT_PER_KM + package_weight_kg * PAYLOAD_PERCENT_PER_KM_PER_KG)
    return TAKEOFF_LANDING_OVERHEAD_PERCENT + cruise_usage


def has_sufficient_battery(
    current_battery_percent: float,
    estimated_usage_percent: float,
    reserve_percent: float,
) -> bool:
    return current_battery_percent - estimated_usage_percent >= reserve_percent
