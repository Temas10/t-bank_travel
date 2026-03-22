from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.item_service import ItemService, ConflictException
from app.schemas import PlanItemCreate, PlanItemUpdate, PlanItemOut, ConflictResolution
from app.core.websocket_manager import manager

router = APIRouter(prefix="/trips/{trip_id}/items", tags=["items"])

@router.post("/", response_model=PlanItemOut)
def create_item(trip_id: int, item: PlanItemCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), user_id: int = 1):
    service = ItemService(db)
    new_item = service.create_item(trip_id, user_id, item)
    # Отправляем уведомление в фоне
    background_tasks.add_task(manager.broadcast, trip_id, {
        "event": "item_created",
        "item": PlanItemOut.model_validate(new_item).model_dump()
    })
    return new_item

@router.put("/{item_id}", response_model=PlanItemOut)
def update_item(trip_id: int, item_id: int, update: PlanItemUpdate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), user_id: int = 1):
    service = ItemService(db)
    try:
        updated = service.update_item(item_id, user_id, update, client_version=update.version)
        background_tasks.add_task(manager.broadcast, trip_id, {"event": "item_updated", "item": PlanItemOut.model_validate(updated).model_dump()})
        return updated
    except ConflictException as e:
        raise HTTPException(status_code=409, detail={
            "conflict_type": e.conflict_type,
            "current_item": PlanItemOut.model_validate(e.current_item).model_dump(),
            "attempted_update": update.model_dump()
        })

@router.post("/{item_id}/resolve", response_model=PlanItemOut)
def resolve_item_conflict(trip_id: int, item_id: int, resolution: ConflictResolution, background_tasks: BackgroundTasks, db: Session = Depends(get_db), user_id: int = 1):
    service = ItemService(db)
    resolved = service.resolve_conflict(item_id, user_id, resolution)
    background_tasks.add_task(manager.broadcast, trip_id, {"event": "item_resolved", "item": PlanItemOut.model_validate(resolved).model_dump()})
    return resolved