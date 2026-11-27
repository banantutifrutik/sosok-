from datetime import datetime, timezone
from fastapi import WebSocket


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ConnectionManager:
    """
    Хранит WebSocket-соединения по username.
    Поддерживает broadcast и targeted-отправку.
    """

    def __init__(self):
        # username -> WebSocket
        self.active: dict[str, WebSocket] = {}

    async def connect(self, username: str, ws: WebSocket) -> bool:
        await ws.accept()
        if username in self.active:
            await ws.send_json({
                "type": "error",
                "text": f"Имя '{username}' уже занято",
                "timestamp": now_iso(),
            })
            await ws.close(code=4001)
            return False
        self.active[username] = ws
        return True

    def disconnect(self, username: str):
        self.active.pop(username, None)

    def online_users(self) -> list[str]:
        return sorted(self.active.keys())

    async def send_to(self, username: str, payload: dict) -> bool:
        """Targeted-отправка одному пользователю."""
        ws = self.active.get(username)
        if not ws:
            return False
        try:
            await ws.send_json(payload)
            return True
        except Exception:
            self.disconnect(username)
            return False

    async def broadcast(self, payload: dict, exclude: set[str] | None = None):
        exclude = exclude or set()
        dead = []
        for u, ws in list(self.active.items()):
            if u in exclude:
                continue
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(u)
        for u in dead:
            self.disconnect(u)


manager = ConnectionManager()