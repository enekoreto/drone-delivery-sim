from __future__ import annotations

import asyncio
import contextlib
import time
from typing import Any

from app.config import Settings
from app.drone_adapter import StatusCallback
from app.models import DeliveryRequest, MissionStatus, Telemetry
from app.utils.geo import Coordinate, haversine_distance_m


class Px4ConnectionError(RuntimeError):
    pass


class MavsdkDroneAdapter:
    """Primary PX4 SITL adapter.

    The adapter speaks MAVLink through MAVSDK and targets PX4 SITL at
    `udp://:14540` by default. MAVSDK is imported lazily so unit tests and mock
    runs do not require PX4, Gazebo, or a live MAVLink endpoint.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.home = Coordinate(settings.home_latitude, settings.home_longitude)
        self._drone: Any | None = None
        self._telemetry_tasks: list[asyncio.Task[None]] = []
        self._connected = False
        self._cancel_requested = False
        self._absolute_altitude_m = 0.0
        self.telemetry = Telemetry(
            latitude=self.home.latitude,
            longitude=self.home.longitude,
            altitude_m=0.0,
            ground_speed_mps=0.0,
            battery_percent=100.0,
            flight_mode="PX4_DISCONNECTED",
            armed=False,
            current_mission_status=None,
        )

    async def run_delivery_mission(self, request: DeliveryRequest, on_status: StatusCallback) -> MissionStatus:
        self._cancel_requested = False
        pickup = Coordinate(request.pickup_latitude, request.pickup_longitude)
        delivery = Coordinate(request.delivery_latitude, request.delivery_longitude)
        try:
            await self.connect()

            await self.arm()
            await on_status(MissionStatus.TAKEOFF)
            await self.takeoff(self.settings.cruise_altitude_m)

            await on_status(MissionStatus.FLYING_TO_PICKUP)
            await self.goto_location(pickup, self.settings.cruise_altitude_m)

            await on_status(MissionStatus.PICKING_UP)
            await self.land()
            await self._payload_wait("PX4_PICKUP_HOLD", seconds=2.0)

            await on_status(MissionStatus.TAKEOFF)
            await self.arm()
            await self.takeoff(self.settings.cruise_altitude_m)

            await on_status(MissionStatus.FLYING_TO_DELIVERY)
            await self.goto_location(delivery, self.settings.cruise_altitude_m)

            await on_status(MissionStatus.LANDING)
            await self.land()

            await on_status(MissionStatus.DELIVERED)
            await self._payload_wait("PX4_DELIVERY_HOLD", seconds=2.0)

            await on_status(MissionStatus.RETURNING_HOME)
            await self.arm()
            await self.takeoff(self.settings.cruise_altitude_m)
            await self.return_to_launch()

            await on_status(MissionStatus.COMPLETED)
            self.telemetry.current_mission_status = MissionStatus.COMPLETED
            return MissionStatus.COMPLETED
        except asyncio.CancelledError:
            await self.cancel_mission()
            await on_status(MissionStatus.CANCELLED)
            return MissionStatus.CANCELLED
        except Exception:
            await on_status(MissionStatus.FAILED)
            self.telemetry.flight_mode = "PX4_FAILSAFE"
            self.telemetry.current_mission_status = MissionStatus.FAILED
            return MissionStatus.FAILED

    async def connect(self) -> None:
        if self._connected:
            return

        try:
            from mavsdk import System
        except ImportError as exc:
            raise Px4ConnectionError(
                "MAVSDK is not installed. Install the PX4 extras or run with ADAPTER_MODE=mock."
            ) from exc

        self._drone = System()
        await self._drone.connect(system_address=self.settings.mavsdk_system_address)
        await self._wait_for_connection()
        self._start_telemetry_streams()
        self.telemetry.flight_mode = "PX4_CONNECTED"

    async def arm(self) -> None:
        drone = await self._require_drone()
        await drone.action.arm()
        self.telemetry.armed = True
        self.telemetry.flight_mode = "PX4_ARMED"

    async def takeoff(self, altitude_m: float) -> None:
        drone = await self._require_drone()
        await drone.action.set_takeoff_altitude(altitude_m)
        await drone.action.takeoff()
        self.telemetry.flight_mode = "PX4_TAKEOFF"
        await self._wait_for_relative_altitude(altitude_m * 0.75)

    async def goto_location(self, coordinate: Coordinate, relative_altitude_m: float) -> None:
        drone = await self._require_drone()
        ground_absolute_altitude = max(0.0, self._absolute_altitude_m - self.telemetry.altitude_m)
        target_absolute_altitude = ground_absolute_altitude + relative_altitude_m
        await drone.action.goto_location(
            coordinate.latitude,
            coordinate.longitude,
            target_absolute_altitude,
            0.0,
        )
        self.telemetry.flight_mode = "PX4_MISSION"
        await self._wait_until_near(coordinate)

    async def land(self) -> None:
        drone = await self._require_drone()
        await drone.action.land()
        self.telemetry.flight_mode = "PX4_LAND"
        await self._wait_for_relative_altitude(1.0, below=True)
        self.telemetry.armed = False

    async def return_to_launch(self) -> None:
        drone = await self._require_drone()
        await drone.action.return_to_launch()
        self.telemetry.flight_mode = "PX4_RTL"
        await self._wait_until_near(self.home)
        await self._wait_for_relative_altitude(1.5, below=True)

    async def cancel_mission(self) -> None:
        self._cancel_requested = True
        if self._drone is not None:
            with contextlib.suppress(Exception):
                await self._drone.action.return_to_launch()
        self.telemetry.flight_mode = "PX4_CANCEL_RTL"
        self.telemetry.current_mission_status = MissionStatus.CANCELLED

    def get_telemetry(self) -> Telemetry:
        return self.telemetry.model_copy()

    async def close(self) -> None:
        for task in self._telemetry_tasks:
            task.cancel()
        for task in self._telemetry_tasks:
            with contextlib.suppress(asyncio.CancelledError):
                await task
        self._telemetry_tasks.clear()

    async def _require_drone(self) -> Any:
        if not self._connected:
            await self.connect()
        if self._drone is None:
            raise Px4ConnectionError("PX4 drone connection is not initialized")
        return self._drone

    async def _wait_for_connection(self) -> None:
        if self._drone is None:
            raise Px4ConnectionError("PX4 drone connection is not initialized")
        deadline = time.monotonic() + self.settings.px4_connection_timeout_s
        async for state in self._drone.core.connection_state():
            if state.is_connected:
                self._connected = True
                return
            if time.monotonic() > deadline:
                break
        raise Px4ConnectionError(
            f"timed out connecting to PX4 at {self.settings.mavsdk_system_address}"
        )

    def _start_telemetry_streams(self) -> None:
        if self._telemetry_tasks:
            return
        self._telemetry_tasks = [
            asyncio.create_task(self._watch_position()),
            asyncio.create_task(self._watch_battery()),
            asyncio.create_task(self._watch_flight_mode()),
            asyncio.create_task(self._watch_armed()),
            asyncio.create_task(self._watch_velocity()),
        ]

    async def _watch_position(self) -> None:
        assert self._drone is not None
        async for position in self._drone.telemetry.position():
            self.telemetry.latitude = position.latitude_deg
            self.telemetry.longitude = position.longitude_deg
            self.telemetry.altitude_m = max(0.0, position.relative_altitude_m)
            self._absolute_altitude_m = position.absolute_altitude_m

    async def _watch_battery(self) -> None:
        assert self._drone is not None
        async for battery in self._drone.telemetry.battery():
            self.telemetry.battery_percent = max(0.0, min(100.0, battery.remaining_percent * 100.0))

    async def _watch_flight_mode(self) -> None:
        assert self._drone is not None
        async for mode in self._drone.telemetry.flight_mode():
            self.telemetry.flight_mode = f"PX4_{mode}"

    async def _watch_armed(self) -> None:
        assert self._drone is not None
        async for armed in self._drone.telemetry.armed():
            self.telemetry.armed = bool(armed)

    async def _watch_velocity(self) -> None:
        assert self._drone is not None
        async for velocity in self._drone.telemetry.velocity_ned():
            north = velocity.north_m_s
            east = velocity.east_m_s
            self.telemetry.ground_speed_mps = (north * north + east * east) ** 0.5

    async def _wait_for_relative_altitude(self, altitude_m: float, below: bool = False) -> None:
        deadline = time.monotonic() + self.settings.px4_action_timeout_s
        while time.monotonic() < deadline:
            self._raise_if_cancelled_or_low_battery()
            if below and self.telemetry.altitude_m <= altitude_m:
                return
            if not below and self.telemetry.altitude_m >= altitude_m:
                return
            await asyncio.sleep(0.5)
        raise TimeoutError("PX4 altitude target was not reached in time")

    async def _wait_until_near(self, coordinate: Coordinate, radius_m: float = 8.0) -> None:
        deadline = time.monotonic() + self.settings.px4_action_timeout_s
        while time.monotonic() < deadline:
            self._raise_if_cancelled_or_low_battery()
            current = Coordinate(self.telemetry.latitude, self.telemetry.longitude)
            if haversine_distance_m(current, coordinate) <= radius_m:
                return
            await asyncio.sleep(0.5)
        raise TimeoutError("PX4 waypoint target was not reached in time")

    async def _payload_wait(self, flight_mode: str, seconds: float) -> None:
        self.telemetry.flight_mode = flight_mode
        end_time = time.monotonic() + seconds
        while time.monotonic() < end_time:
            self._raise_if_cancelled_or_low_battery()
            await asyncio.sleep(0.2)

    def _raise_if_cancelled_or_low_battery(self) -> None:
        if self._cancel_requested:
            raise asyncio.CancelledError
        if self.telemetry.battery_percent < self.settings.min_battery_percent:
            raise RuntimeError("PX4 battery below mission minimum")
