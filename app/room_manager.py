from fastapi import WebSocket


class RoomManager:
    def __init__(self) -> None:
        # room_id -> list of (username, websocket)
        self._rooms: dict[str, list[tuple[str, WebSocket]]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms.setdefault(room_id, []).append((username, websocket))

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        conns = self._rooms.get(room_id)
        if not conns:
            return
        self._rooms[room_id] = [
            (u, ws) for (u, ws) in conns if ws is not websocket
        ]
        if not self._rooms[room_id]:
            del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict) -> None:
        for _, ws in list(self._rooms.get(room_id, [])):
            await ws.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return [u for (u, _) in self._rooms.get(room_id, [])]


manager = RoomManager()
