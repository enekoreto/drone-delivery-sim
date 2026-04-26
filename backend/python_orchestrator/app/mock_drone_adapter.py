from __future__ import annotations

import asyncio

from app.config import Settings
from app.drone_adapter import StatusCallback
from app.models import DeliveryRequest, MissionStatus, Telemetry
from app.utils.battery import estimate_battery_usage_percent
from app.utils.geo import Coordinate, haversine_distance_m, interpolate


class MockDroneAdapter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.home = Coordinate(settings.home_latitude, settings.home_longitude)
        self.telemetry = Telemetry(
            latitude=self.home.latitude,
            longitude=self.home.longitude,
            altitude_m=0.0,
            ground_speed_mps=0.0,
            battery_percent=100.0,
            flight_mode="STANDBY",
            armed=False,
            current_mission_status=None,
        )
        self._cancel_requested = False

    async def run_delivery_mission(self, request: DeliveryRequest, on_status: StatusCallback) -> MissionStatus:
        self._cancel_requested = False
        pickup = Coordinate(request.pickup_latitude, request.pickup_longitude)
        delivery = Coordinate(request.delivery_latitude, request.delivery_longitude)
        try:
            await self.arm()
            await on_status(MissionStatus.TAKEOFF)
            await self.takeoff(self.settings.cruise_altitude_m)

            await on_status(MissionStatus.FLYING_TO_PICKUP)
            await self.goto_location(pickup, MissionStatus.FLYING_TO_PICKUP, request.package_weight_kg)

            await on_status(MissionStatus.PICKING_UP)
            await self._wait_with_drain(1.0, "PICKUP_HOLD")

            await on_status(MissionStatus.FLYING_TO_DELIVERY)
            await self.goto_location(delivery, MissionStatus.FLYING_TO_DELIVERY, request.package_weight_kg)

            await on_status(MissionStatus.LANDING)
            await self.land()

            await on_status(MissionStatus.DELIVERED)
            await self._wait_with_drain(1.0, "DELIVERED")

            await on_status(MissionStatus.RETURNING_HOME)
            await self.takeoff(self.settings.cruise_altitude_m)
            await self.goto_location(self.home, MissionStatus.RETURNING_HOME, 0.0)
            await self.land()

            await on_status(MissionStatus.COMPLETED)
            self.telemetry.current_mission_status = MissionStatus.COMPLETED
            return MissionStatus.COMPLETED
        except asyncio.CancelledError:
            await self.cancel_mission()
            await on_status(MissionStatus.CANCELLED)
            return MissionStatus.CANCELLED
        except RuntimeError:
            await on_status(MissionStatus.FAILED)
            self.telemetry.flight_mode = "FAILSAFE"
            self.telemetry.current_mission_status = MissionStatus.FAILED
            return MissionStatus.FAILED

    async def arm(self) -> None:
        self.telemetry.armed = True
        self.telemetry.flight_mode = "ARMED"
        await asyncio.sleep(0.05)

    async def takeoff(self, target_altitude_m: float) -> None:
        self.telemetry.flight_mode = "TAKEOFF"
        for step in range(1, 8):
            self._check_cancelled_and_battery()
            self.telemetry.altitude_m = target_altitude_m * step / 7
            self.telemetry.ground_speed_mps = 1.5
            self._drain_battery(0.25)
            await asyncio.sleep(0.05)

    async def goto_location(self, target: Coordinate, status: MissionStatus, package_weight_kg: float) -> None:
        start = Coordinate(self.telemetry.latitude, self.telemetry.longitude)
        distance = haversine_distance_m(start, target)
        steps = max(8, min(60, int(distance / 30)))
        usage = estimate_battery_usage_percent(distance, package_weight_kg) / steps
        self.telemetry.flight_mode = "MISSION"
        self.telemetry.current_mission_status = status
        for step in range(1, steps + 1):
            self._check_cancelled_and_battery()
            point = interpolate(start, target, step / steps)
            self.telemetry.latitude = point.latitude
            self.telemetry.longitude = point.longitude
            self.telemetry.altitude_m = self.settings.cruise_altitude_m
            self.telemetry.ground_speed_mps = 8.0
            self._drain_battery(usage)
            await asyncio.sleep(0.05)

    async def land(self) -> None:
        self.telemetry.flight_mode = "LAND"
        start_altitude = self.telemetry.altitude_m
        for step in range(1, 8):
            self._check_cancelled_and_battery()
            self.telemetry.altitude_m = max(0.0, start_altitude * (1 - step / 7))
            self.telemetry.ground_speed_mps = 0.8
            self._drain_battery(0.15)
            await asyncio.sleep(0.05)
        self.telemetry.ground_speed_mps = 0.0
        self.telemetry.armed = False

    async def cancel_mission(self) -> None:
        self._cancel_requested = True
        self.telemetry.flight_mode = "CANCELLED"
        self.telemetry.current_mission_status = MissionStatus.CANCELLED
        self.telemetry.ground_speed_mps = 0.0
        await asyncio.sleep(0)

    def get_telemetry(self) -> Telemetry:
        return self.telemetry.model_copy()

    async def _wait_with_drain(self, seconds: float, flight_mode: str) -> None:
        self.telemetry.flight_mode = flight_mode
        self.telemetry.ground_speed_mps = 0.0
        for _ in range(max(1, int(seconds / 0.1))):
            self._check_cancelled_and_battery()
            self._drain_battery(0.05)
            await asyncio.sleep(0.1)

    def _drain_battery(self, amount: float) -> None:
        self.telemetry.battery_percent = max(0.0, self.telemetry.battery_percent - amount)

    def _check_cancelled_and_battery(self) -> None:
        if self._cancel_requested:
            raise asyncio.CancelledError
        if self.telemetry.battery_percent < self.settings.min_battery_percent:
            raise RuntimeError("battery below mission minimum")
