from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Trip
from app.schemas import TripCreate, TripOut

router = APIRouter(prefix="/trips", tags=["trips"])

@router.post("/", response_model=TripOut)
def create_trip(trip: TripCreate, db: Session = Depends(get_db), user_id: int = 1):
    new_trip = Trip(
        name=trip.name,
        start_date=trip.start_date,
        end_date=trip.end_date,
        owner_id=user_id,
        members=[user_id]
    )
    db.add(new_trip)
    db.commit()
    db.refresh(new_trip)
    return new_trip