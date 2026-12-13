"""Service layer: use cases. Depends on domain and repository, never on the API layer."""

from __future__ import annotations

from app.domain import Status, Task
from app.repository import InMemoryTaskRepository

MAX_TITLE_LENGTH = 200


class ValidationError(ValueError):
    """Raised when input breaks a business rule."""


class TaskService:
    def __init__(self, repository: InMemoryTaskRepository) -> None:
        self._repository = repository

    def create(self, title: str) -> Task:
        clean = title.strip()
        if not clean:
            raise ValidationError("Title must not be empty")
        if len(clean) > MAX_TITLE_LENGTH:
            raise ValidationError(f"Title must be at most {MAX_TITLE_LENGTH} characters")
        return self._repository.add(clean)

    def get(self, task_id: int) -> Task:
        return self._repository.get(task_id)

    def list(self, status: Status | None = None) -> list[Task]:
        tasks = self._repository.list()
        if status is None:
            return tasks
        return [t for t in tasks if t.status == status]

    def change_status(self, task_id: int, status: Status) -> Task:
        task = self._repository.get(task_id)
        task.move_to(status)
        return task

    def delete(self, task_id: int) -> None:
        self._repository.delete(task_id)
