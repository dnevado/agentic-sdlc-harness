"""Repository layer: storage. Depends only on the domain layer."""

from __future__ import annotations

from app.domain import Task


class TaskNotFoundError(LookupError):
    """Raised when a task id does not exist."""


class InMemoryTaskRepository:
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def add(self, title: str) -> Task:
        task = Task(id=self._next_id, title=title)
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> Task:
        try:
            return self._tasks[task_id]
        except KeyError as exc:
            raise TaskNotFoundError(task_id) from exc

    def list(self) -> list[Task]:
        return sorted(self._tasks.values(), key=lambda t: t.id)

    def delete(self, task_id: int) -> None:
        if task_id not in self._tasks:
            raise TaskNotFoundError(task_id)
        del self._tasks[task_id]
