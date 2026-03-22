from fastapi import WebSocket, WebSocketDisconnect, APIRouter
from app.core.websocket_manager import manager

router = APIRouter()

@router.websocket("/ws/{trip_id}")
async def websocket_endpoint(websocket: WebSocket, trip_id: int, user_id: int = 1):
    await manager.connect(websocket, trip_id, user_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, trip_id)