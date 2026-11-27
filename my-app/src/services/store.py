from models.task import Task


class TaskStore:
    """In-memory хранилище задач (для демо)."""

    def __init__(self):
        self._tasks: dict[str, Task] = {}
        self._seed()

    def _seed(self):
        for title, status in [
            ("Настроить CI/CD", "todo"),
            ("Написать API", "doing"),
            ("Свёрстать макет", "done"),
        ]:
            t = Task(title=title)
            t.status = status
            self._tasks[t.id] = t

    def all(self) -> list[Task]:
        return sorted(self._tasks.values(), key=lambda t: t.created_at)

    def get(self, task_id: str) -> Task | None:
        return self._tasks.get(task_id)

    def create(self, **kwargs) -> Task:
        t = Task(**kwargs)
        self._tasks[t.id] = t
        return t

    def delete(self, task_id: str) -> bool:
        return self._tasks.pop(task_id, None) is not None


store = TaskStore()