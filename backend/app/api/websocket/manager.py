from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.rooms: dict[str, set[WebSocket]] = {}

    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self.rooms.setdefault(session_id, set()).add(websocket)

    def disconnect(self, session_id: str, websocket: WebSocket):
        room = self.rooms.get(session_id)
        if room:
            room.discard(websocket)
            if not room:
                self.rooms.pop(session_id, None)

    async def send_personal(self, websocket: WebSocket, message: dict):
        await websocket.send_json(message)

    async def broadcast(self, session_id: str, message: dict):
        for websocket in tuple(self.rooms.get(session_id, set())):
            await websocket.send_json(message)
