from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PX4 Autonomous Delivery Simulator"
    adapter_mode: str = "px4"
    mavsdk_system_address: str = "udp://:14540"
    px4_connection_timeout_s: float = 30.0
    px4_action_timeout_s: float = 120.0
    cors_allow_origins: str = "*"
    home_latitude: float = 47.397742
    home_longitude: float = 8.545594
    max_payload_kg: float = 2.5
    max_route_distance_m: float = 8000.0
    max_battery_usage_percent: float = 70.0
    return_home_reserve_percent: float = 20.0
    min_battery_percent: float = 18.0
    cruise_altitude_m: float = 35.0

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
