"""API layer: HTTP only. Talks to the service layer, never to the repository directly."""

from __future__ import annotations

from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Response
from pydantic import BaseModel

from app.domain import InvalidTransitionError, Status, Task
from app.repository import InMemoryTaskRepository, TaskNotFoundError
from app.service import TaskService, ValidationError

app = FastAPI(title="Task API", version="0.1.0")

_service = TaskService(InMemoryTaskRepository())


def get_service() -> TaskService:
    return _service


class TaskIn(BaseModel):
    title: str


class StatusIn(BaseModel):
    status: Status


class TaskOut(BaseModel):
    id: int
    title: str
    status: Status
    created_at: datetime

    @classmethod
    def from_domain(cls, task: Task) -> TaskOut:
        return cls(id=task.id, title=task.title, status=task.status, created_at=task.created_at)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/tasks", status_code=201)
def create_task(body: TaskIn, service: TaskService = Depends(get_service)) -> TaskOut:  # noqa: B008
    try:
        return TaskOut.from_domain(service.create(body.title))
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/tasks")
def list_tasks(
    status: Status | None = None,
    service: TaskService = Depends(get_service),  # noqa: B008
) -> list[TaskOut]:
    return [TaskOut.from_domain(t) for t in service.list(status)]


@app.get("/tasks/{task_id}")
def get_task(task_id: int, service: TaskService = Depends(get_service)) -> TaskOut:  # noqa: B008
    try:
        return TaskOut.from_domain(service.get(task_id))
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Task not found") from exc


@app.patch("/tasks/{task_id}/status")
def change_status(
    task_id: int,
    body: StatusIn,
    service: TaskService = Depends(get_service),  # noqa: B008
) -> TaskOut:
    try:
        return TaskOut.from_domain(service.change_status(task_id, body.status))
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Task not found") from exc
    except InvalidTransitionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, service: TaskService = Depends(get_service)) -> Response:  # noqa: B008
    try:
        service.delete(task_id)
    except TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Task not found") from exc
    return Response(status_code=204)
