from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from app.config import Settings
from app.drone_adapter import DroneAdapter
from app.mavsdk_adapter import MavsdkDroneAdapter
from app.mission_validator import MissionValidator
from app.mock_drone_adapter import MockDroneAdapter
from app.models import DeliveryRequest, MissionStatus
from app.schemas import DeliveryRequestCreate
from app.telemetry_service import TelemetryService


class MissionOrchestrator:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.validator = MissionValidator(settings)
        self.drone: DroneAdapter = self._build_drone_adapter(settings)
        self.telemetry_service = TelemetryService(self.drone.get_telemetry())
        self._requests: dict[str, DeliveryRequest] = {}
        self._tasks: dict[str, asyncio.Task[MissionStatus]] = {}

    def create_request(self, payload: DeliveryRequestCreate) -> DeliveryRequest:
        request = DeliveryRequest(**payload.model_dump())
        self._requests[request.id] = request
        self._validate_request(request)
        return request

    def list_requests(self) -> list[DeliveryRequest]:
        return sorted(self._requests.values(), key=lambda request: request.created_at, reverse=True)

    def get_request(self, request_id: str) -> DeliveryRequest | None:
        return self._requests.get(request_id)

    async def start_request(self, request_id: str) -> DeliveryRequest:
        request = self._require_request(request_id)
        if request.status == MissionStatus.REJECTED:
            raise ValueError("rejected missions cannot be started")
        if request.status not in {MissionStatus.ACCEPTED, MissionStatus.PENDING}:
            raise ValueError(f"mission cannot be started from status {request.status}")
        if request.status == MissionStatus.PENDING:
            self._validate_request(request)
            if request.status == MissionStatus.REJECTED:
                raise ValueError("mission failed validation")

        task = asyncio.create_task(self._run_request(request))
        self._tasks[request.id] = task
        return request

    async def cancel_request(self, request_id: str) -> DeliveryRequest:
        request = self._require_request(request_id)
        task = self._tasks.get(request_id)
        if task and not task.done():
            await self.drone.cancel_mission()
            task.cancel()
        self._set_status(request, MissionStatus.CANCELLED)
        return request

    def latest_telemetry(self):
        self.telemetry_service.update(self.drone.get_telemetry())
        return self.telemetry_service.latest()

    async def _run_request(self, request: DeliveryRequest) -> MissionStatus:
        async def on_status(status: MissionStatus) -> None:
            self._set_status(request, status)
            self.telemetry_service.update(self.drone.get_telemetry(), status)

        final_status = await self.drone.run_delivery_mission(request, on_status)
        self._set_status(request, final_status)
        self.telemetry_service.update(self.drone.get_telemetry(), final_status)
        return final_status

    def _validate_request(self, request: DeliveryRequest) -> None:
        self._set_status(request, MissionStatus.VALIDATING)
        result = self.validator.validate(request)
        request.validation_errors = result.errors
        self._set_status(request, MissionStatus.ACCEPTED if result.accepted else MissionStatus.REJECTED)

    def _set_status(self, request: DeliveryRequest, status: MissionStatus) -> None:
        request.status = status
        request.updated_at = datetime.now(timezone.utc)

    def _require_request(self, request_id: str) -> DeliveryRequest:
        request = self.get_request(request_id)
        if request is None:
            raise KeyError(request_id)
        return request

    @staticmethod
    def _build_drone_adapter(settings: Settings) -> DroneAdapter:
        mode = settings.adapter_mode.lower()
        if mode == "px4":
            return MavsdkDroneAdapter(settings)
        if mode == "mock":
            return MockDroneAdapter(settings)
        raise ValueError(f"unsupported adapter mode: {settings.adapter_mode}")
