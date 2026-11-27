from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.manager import manager, now_iso

router = APIRouter(tags=["ws"])


@router.websocket("/ws/{username}")
async def chat_ws(ws: WebSocket, username: str):
    username = username.strip()
    if not username:
        await ws.close(code=4000)
        return

    if not await manager.connect(username, ws):
        return

    # системное уведомление остальным
    await manager.broadcast({
        "type": "system",
        "text": f"{username} присоединился",
        "timestamp": now_iso(),
        "users": manager.online_users(),
    }, exclude={username})

    # приветствие самому
    await manager.send_to(username, {
        "type": "system",
        "text": f"Добро пожаловать, {username}",
        "timestamp": now_iso(),
        "users": manager.online_users(),
    })

    try:
        while True:
            data = await ws.receive_json()
            text = (data.get("text") or "").strip()
            if not text:
                continue
            await manager.broadcast({
                "type": "message",
                "username": username,
                "text": text,
                "timestamp": now_iso(),
            })
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        manager.disconnect(username)
        await manager.broadcast({
            "type": "system",
            "text": f"{username} покинул чат",
            "timestamp": now_iso(),
            "users": manager.online_users(),
        })