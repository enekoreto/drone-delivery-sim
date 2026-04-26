from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app
from app.mission_orchestrator import MissionOrchestrator


def delivery_payload() -> dict:
    return {
        "pickup_latitude": 47.398,
        "pickup_longitude": 8.546,
        "delivery_latitude": 47.399,
        "delivery_longitude": 8.547,
        "package_weight_kg": 1.2,
        "priority": "HIGH",
        "notes": "API test delivery",
    }


def test_health_reports_px4_default() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["adapter_mode"] == "px4"
    assert response.json()["px4_primary"] is True


def test_create_and_fetch_delivery_request() -> None:
    with TestClient(app) as client:
        response = client.post("/delivery-requests", json=delivery_payload())
        assert response.status_code == 201
        created = response.json()

        list_response = client.get("/delivery-requests")
        fetch_response = client.get(f"/delivery-requests/{created['id']}")

    assert created["status"] == "ACCEPTED"
    assert list_response.status_code == 200
    assert fetch_response.status_code == 200
    assert fetch_response.json()["id"] == created["id"]


def test_start_and_cancel_request_in_mock_mode() -> None:
    with TestClient(app) as client:
        app.state.orchestrator = MissionOrchestrator(Settings(adapter_mode="mock"))
        created = client.post("/delivery-requests", json=delivery_payload()).json()

        start_response = client.post(f"/delivery-requests/{created['id']}/start")
        cancel_response = client.post(f"/delivery-requests/{created['id']}/cancel")

    assert start_response.status_code == 200
    assert start_response.json()["message"] == "mission start requested"
    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "CANCELLED"


def test_latest_telemetry_shape() -> None:
    with TestClient(app) as client:
        response = client.get("/telemetry/latest")

    assert response.status_code == 200
    body = response.json()
    assert {"latitude", "longitude", "altitude_m", "ground_speed_mps", "battery_percent", "flight_mode", "armed"}.issubset(body)
