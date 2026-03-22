from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum

class PlanItemType(str, Enum):
    FLIGHT = "flight"
    HOTEL = "hotel"
    ACTIVITY = "activity"

class ItemStatus(str, Enum):
    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    DELETED = "deleted"

class PlanItemBase(BaseModel):
    type: PlanItemType
    data: Dict[str, Any]
    group_id: Optional[int] = None

class PlanItemCreate(PlanItemBase):
    pass

class PlanItemUpdate(BaseModel):
    data: Optional[Dict[str, Any]] = None
    status: Optional[ItemStatus] = None
    version: int

class PlanItemOut(PlanItemBase):
    id: int
    trip_id: int
    status: ItemStatus
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime]
    version: int

    class Config:
        from_attributes = True

class ConflictResolution(BaseModel):
    strategy: str
    resolved_data: Optional[Dict[str, Any]] = None

class TripCreate(BaseModel):
    name: str
    start_date: datetime
    end_date: datetime

class TripOut(BaseModel):
    id: int
    name: str
    start_date: datetime
    end_date: datetime
    owner_id: int
    members: List[int]
    version: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True