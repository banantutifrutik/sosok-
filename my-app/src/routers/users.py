from fastapi import APIRouter, Request
from models.schemas import UserOut
from services.manager import manager
from services.store import store

router = APIRouter(prefix="/api/users", tags=["users"])

# username -> avatar_url (in-memory)
_avatars: dict[str, str] = {}


@router.get("", response_model=list[UserOut])
def list_users():
    online = set(manager.online_users())
    # все известные пользователи = online + назначенные на задачи
    known = set(online)
    for t in store.all():
        if t.assignee:
            known.add(t.assignee)
    return [
        {"username": u, "avatar_url": _avatars.get(u), "online": u in online}
        for u in sorted(known)
    ]


@router.post("/{username}/avatar")
def set_avatar(username: str, url: str):
    _avatars[username] = url
    return {"username": username, "avatar_url": url}


def get_avatar(username: str) -> str | None:
    return _avatars.get(username)