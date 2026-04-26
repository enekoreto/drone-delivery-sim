from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class MissionStatus(str, Enum):
    PENDING = "PENDING"
    VALIDATING = "VALIDATING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    TAKEOFF = "TAKEOFF"
    FLYING_TO_PICKUP = "FLYING_TO_PICKUP"
    PICKING_UP = "PICKING_UP"
    FLYING_TO_DELIVERY = "FLYING_TO_DELIVERY"
    LANDING = "LANDING"
    DELIVERED = "DELIVERED"
    RETURNING_HOME = "RETURNING_HOME"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class MissionPriority(str, Enum):
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    URGENT = "URGENT"


class DeliveryRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    pickup_latitude: float
    pickup_longitude: float
    delivery_latitude: float
    delivery_longitude: float
    package_weight_kg: float = Field(gt=0)
    priority: MissionPriority = MissionPriority.NORMAL
    notes: str | None = None
    status: MissionStatus = MissionStatus.PENDING
    validation_errors: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def touch(self) -> None:
        self.updated_at = datetime.now(timezone.utc)


class Telemetry(BaseModel):
    latitude: float
    longitude: float
    altitude_m: float
    ground_speed_mps: float
    battery_percent: float
    flight_mode: str
    armed: bool
    current_mission_status: MissionStatus | None = None
