from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.room_manager import manager
from app.schemas import RoomUsers

router = APIRouter(tags=["rooms"])

MAX_MESSAGE_LEN = 300


@router.websocket("/ws/rooms/{room_id}")
async def room_ws(websocket: WebSocket, room_id: str, username: str | None = None):
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return

    await manager.connect(room_id, username, websocket)
    await manager.broadcast(
        room_id,
        {"type": "system", "room_id": room_id, "username": username, "event": "join"},
    )

    try:
        while True:
            data = await websocket.receive_json()
            text = data.get("text", "")
            if len(text) > MAX_MESSAGE_LEN:
                await websocket.send_json(
                    {"type": "error", "detail": "Message is too long"}
                )
                continue
            await manager.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        manager.disconnect(room_id, username, websocket)
        await manager.broadcast(
            room_id,
            {"type": "system", "room_id": room_id, "username": username, "event": "leave"},
        )


@router.get("/rooms/{room_id}/users", response_model=RoomUsers, tags=["rooms"])
def room_users(room_id: str) -> RoomUsers:
    return RoomUsers(room_id=room_id, users=manager.get_users(room_id))
