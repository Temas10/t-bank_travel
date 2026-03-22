from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Enum, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class TripStatus(enum.Enum):
    PLANNING = "planning"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"

class PlanItemType(enum.Enum):
    FLIGHT = "flight"
    HOTEL = "hotel"
    ACTIVITY = "activity"

class ItemStatus(enum.Enum):
    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    DELETED = "deleted"

class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    owner_id = Column(Integer, nullable=False)
    members = Column(JSON, default=list)
    status = Column(Enum(TripStatus), default=TripStatus.PLANNING)
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

    items = relationship("PlanItem", back_populates="trip")
    suggestion_groups = relationship("SuggestionGroup", back_populates="trip")

class PlanItem(Base):
    __tablename__ = "plan_items"
    __table_args__ = (Index("ix_trip_type", "trip_id", "type"),)

    id = Column(Integer, primary_key=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    type = Column(Enum(PlanItemType), nullable=False)
    data = Column(JSON, nullable=False)
    status = Column(Enum(ItemStatus), default=ItemStatus.PROPOSED)
    group_id = Column(Integer, ForeignKey("suggestion_groups.id"))
    created_by = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    version = Column(Integer, default=1)

    trip = relationship("Trip", back_populates="items")
    group = relationship("SuggestionGroup", back_populates="items")

class SuggestionGroup(Base):
    __tablename__ = "suggestion_groups"

    id = Column(Integer, primary_key=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    type = Column(Enum(PlanItemType), nullable=False)
    slot_key = Column(String, nullable=False)
    current_item_id = Column(Integer, ForeignKey("plan_items.id"), nullable=True)
    resolved = Column(Boolean, default=False)

    trip = relationship("Trip", back_populates="suggestion_groups")
    items = relationship("PlanItem", back_populates="group")
    current_item = relationship("PlanItem", foreign_keys=[current_item_id])

class Event(Base):
    __tablename__ = "events"
    __table_args__ = (Index("ix_trip_timestamp", "trip_id", "timestamp"),)

    id = Column(Integer, primary_key=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    user_id = Column(Integer, nullable=False)
    action = Column(String, nullable=False)
    item_id = Column(Integer, nullable=True)
    old_value = Column(JSON, nullable=True)
    new_value = Column(JSON, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    client_version = Column(String, nullable=True)
    global_order = Column(Integer, nullable=True)