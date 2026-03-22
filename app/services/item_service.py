from sqlalchemy.orm import Session
from app.models import PlanItem, Event, SuggestionGroup, ItemStatus
from app.schemas import PlanItemCreate, PlanItemUpdate, ConflictResolution
from datetime import datetime
import json

class ConflictException(Exception):
    def __init__(self, conflict_type, current_item, attempted_update):
        self.conflict_type = conflict_type
        self.current_item = current_item
        self.attempted_update = attempted_update

class ItemService:
    def __init__(self, db: Session):
        self.db = db

    def create_item(self, trip_id: int, user_id: int, item_data: PlanItemCreate) -> PlanItem:
        new_item = PlanItem(
            trip_id=trip_id,
            type=item_data.type,
            data=item_data.data,
            status=ItemStatus.PROPOSED,
            group_id=item_data.group_id,
            created_by=user_id
        )
        self.db.add(new_item)
        self.db.commit()
        self.db.refresh(new_item)
        return new_item

    def update_item(self, item_id: int, user_id: int, update_data: PlanItemUpdate, client_version: int) -> PlanItem:
        item = self.db.query(PlanItem).filter(PlanItem.id == item_id).first()
        if not item:
            raise ValueError("Item not found")
        if item.version != client_version:
            raise ConflictException("version_mismatch", item, update_data)
        if update_data.data:
            item.data = update_data.data
        if update_data.status:
            item.status = update_data.status
        item.version += 1
        self.db.commit()
        self.db.refresh(item)
        return item

    def resolve_conflict(self, item_id: int, user_id: int, resolution: ConflictResolution) -> PlanItem:
        item = self.db.query(PlanItem).filter(PlanItem.id == item_id).first()
        if not item:
            raise ValueError("Item not found")
        if resolution.resolved_data:
            item.data = resolution.resolved_data
        item.version += 1
        self.db.commit()
        self.db.refresh(item)
        return item