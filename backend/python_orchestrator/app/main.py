from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.mission_orchestrator import MissionOrchestrator
from app.schemas import DeliveryRequestCreate, DeliveryRequestResponse, MissionActionResponse, TelemetryResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    orchestrator = MissionOrchestrator(get_settings())
    app.state.orchestrator = orchestrator
    yield
    close = getattr(orchestrator.drone, "close", None)
    if close is not None:
        await close()


app = FastAPI(title="PX4 Autonomous Delivery Simulator", version="0.1.0", lifespan=lifespan)
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_allow_origins.split(",")],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def orchestrator() -> MissionOrchestrator:
    return app.state.orchestrator


@app.post("/delivery-requests", response_model=DeliveryRequestResponse, status_code=201)
def create_delivery_request(payload: DeliveryRequestCreate):
    return orchestrator().create_request(payload)


@app.get("/delivery-requests", response_model=list[DeliveryRequestResponse])
def list_delivery_requests():
    return orchestrator().list_requests()


@app.get("/delivery-requests/{request_id}", response_model=DeliveryRequestResponse)
def get_delivery_request(request_id: str):
    request = orchestrator().get_request(request_id)
    if request is None:
        raise HTTPException(status_code=404, detail="delivery request not found")
    return request


@app.post("/delivery-requests/{request_id}/start", response_model=MissionActionResponse)
async def start_delivery_request(request_id: str):
    try:
        request = await orchestrator().start_request(request_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="delivery request not found") from None
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return MissionActionResponse(id=request.id, status=request.status, message="mission start requested")


@app.post("/delivery-requests/{request_id}/cancel", response_model=MissionActionResponse)
async def cancel_delivery_request(request_id: str):
    try:
        request = await orchestrator().cancel_request(request_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="delivery request not found") from None
    return MissionActionResponse(id=request.id, status=request.status, message="mission cancelled")


@app.get("/telemetry/latest", response_model=TelemetryResponse)
def latest_telemetry():
    return orchestrator().latest_telemetry()


@app.get("/health")
def health():
    settings = get_settings()
    return {
        "status": "ok",
        "adapter_mode": settings.adapter_mode,
        "mavsdk_system_address": settings.mavsdk_system_address,
        "px4_primary": settings.adapter_mode.lower() == "px4",
    }
