from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Protocol

from app.models import DeliveryRequest, MissionStatus, Telemetry

StatusCallback = Callable[[MissionStatus], Awaitable[None]]


class DroneAdapter(Protocol):
    async def run_delivery_mission(self, request: DeliveryRequest, on_status: StatusCallback) -> MissionStatus:
        ...

    async def cancel_mission(self) -> None:
        ...

    def get_telemetry(self) -> Telemetry:
        ...
