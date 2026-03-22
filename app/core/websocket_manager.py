from typing import Dict, Set
import asyncio
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, trip_id: int, user_id: int):
        await websocket.accept()
        if trip_id not in self.active_connections:
            self.active_connections[trip_id] = set()
        self.active_connections[trip_id].add(websocket)

    def disconnect(self, websocket: WebSocket, trip_id: int):
        self.active_connections[trip_id].discard(websocket)
        if not self.active_connections[trip_id]:
            del self.active_connections[trip_id]

    async def broadcast(self, trip_id: int, message: dict):
        if trip_id in self.active_connections:
            for connection in self.active_connections[trip_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass

manager = ConnectionManager()