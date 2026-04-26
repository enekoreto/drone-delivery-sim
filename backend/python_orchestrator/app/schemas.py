from pydantic import BaseModel, Field

from app.models import DeliveryRequest, MissionPriority, MissionStatus, Telemetry


class DeliveryRequestCreate(BaseModel):
    pickup_latitude: float
    pickup_longitude: float
    delivery_latitude: float
    delivery_longitude: float
    package_weight_kg: float = Field(gt=0)
    priority: MissionPriority = MissionPriority.NORMAL
    notes: str | None = None


class DeliveryRequestResponse(DeliveryRequest):
    pass


class MissionActionResponse(BaseModel):
    id: str
    status: MissionStatus
    message: str


class TelemetryResponse(Telemetry):
    pass
