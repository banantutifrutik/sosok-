from datetime import datetime
from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    assignee: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None  # todo | doing | done


class TaskOut(BaseModel):
    id: str
    title: str
    description: str
    status: str
    assignee: str | None
    created_at: datetime
    updated_at: datetime


class UserOut(BaseModel):
    username: str
    avatar_url: str | None = None
    online: bool = False


class MessageOut(BaseModel):
    type: str          # "system" | "task" | "targeted" | "error"
    text: str
    timestamp: datetime
    username: str | None = None
    task_id: str | None = None