from fastapi import FastAPI
from app.api import trips, items, websocket
from app.database import engine, Base

app = FastAPI(title="TravelTech")

Base.metadata.create_all(bind=engine)

app.include_router(trips.router)
app.include_router(items.router)
app.include_router(websocket.router)