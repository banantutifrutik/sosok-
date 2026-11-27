from datetime import datetime, timezone
from uuid import uuid4


def now() -> datetime:
    return datetime.now(timezone.utc)


class Task:
    def __init__(self, title: str, description: str = "", assignee: str | None = None):
        self.id = uuid4().hex
        self.title = title
        self.description = description
        self.status = "todo"
        self.assignee = assignee
        self.created_at = now()
        self.updated_at = now()

    def update(self, title=None, description=None, status=None):
        if title is not None:
            self.title = title
        if description is not None:
            self.description = description
        if status is not None and status in ("todo", "doing", "done"):
            self.status = status
        self.updated_at = now()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "assignee": self.assignee,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }