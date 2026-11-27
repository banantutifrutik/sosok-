from fastapi import APIRouter, HTTPException, Request
from models.schemas import TaskCreate, TaskUpdate, TaskOut
from models.task import now
from services.store import store
from services.manager import manager

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


def _full_url(request: Request, path: str | None) -> str | None:
    if not path:
        return None
    return str(request.base_url).rstrip("/") + path


@router.get("", response_model=list[TaskOut])
def list_tasks():
    return [t.to_dict() for t in store.all()]


@router.post("", response_model=TaskOut, status_code=201)
async def create_task(payload: TaskCreate):
    t = store.create(
        title=payload.title,
        description=payload.description,
        assignee=payload.assignee,
    )
    # Broadcast всем + targeted назначенному
    await manager.broadcast({
        "type": "task",
        "text": f"Создана задача «{t.title}»",
        "task_id": t.id,
        "task": t.to_dict(),
        "timestamp": now().isoformat(),
    })
    if t.assignee:
        await manager.send_to(t.assignee, {
            "type": "targeted",
            "text": f"Вам назначена задача «{t.title}»",
            "task_id": t.id,
            "timestamp": now().isoformat(),
        })
    return t.to_dict()


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: str):
    t = store.get(task_id)
    if not t:
        raise HTTPException(404, "Задача не найдена")
    return t.to_dict()


@router.patch("/{task_id}", response_model=TaskOut)
async def update_task(task_id: str, payload: TaskUpdate):
    t = store.get(task_id)
    if not t:
        raise HTTPException(404, "Задача не найдена")
    t.update(title=payload.title, description=payload.description, status=payload.status)
    await manager.broadcast({
        "type": "task",
        "text": f"Задача «{t.title}» обновлена (статус: {t.status})",
        "task_id": t.id,
        "task": t.to_dict(),
        "timestamp": now().isoformat(),
    })
    return t.to_dict()


@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: str):
    t = store.get(task_id)
    if not t:
        raise HTTPException(404, "Задача не найдена")
    title = t.title
    store.delete(task_id)
    await manager.broadcast({
        "type": "task",
        "text": f"Задача «{title}» удалена",
        "task_id": task_id,
        "timestamp": now().isoformat(),
    })
    return None