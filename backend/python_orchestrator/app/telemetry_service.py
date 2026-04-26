from app.models import MissionStatus, Telemetry


class TelemetryService:
    def __init__(self, initial: Telemetry) -> None:
        self._latest = initial

    def update(self, telemetry: Telemetry, status: MissionStatus | None = None) -> None:
        if status is not None:
            telemetry.current_mission_status = status
        self._latest = telemetry

    def latest(self) -> Telemetry:
        return self._latest.model_copy()
