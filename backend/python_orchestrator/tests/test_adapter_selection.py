from app.config import Settings
from app.mavsdk_adapter import MavsdkDroneAdapter
from app.mission_orchestrator import MissionOrchestrator
from app.mock_drone_adapter import MockDroneAdapter


def test_px4_is_default_adapter() -> None:
    orchestrator = MissionOrchestrator(Settings())
    assert isinstance(orchestrator.drone, MavsdkDroneAdapter)


def test_mock_adapter_is_explicit_fallback() -> None:
    orchestrator = MissionOrchestrator(Settings(adapter_mode="mock"))
    assert isinstance(orchestrator.drone, MockDroneAdapter)


def test_px4_adapter_does_not_import_mavsdk_until_connect() -> None:
    adapter = MavsdkDroneAdapter(Settings(adapter_mode="px4"))
    telemetry = adapter.get_telemetry()
    assert telemetry.flight_mode == "PX4_DISCONNECTED"
