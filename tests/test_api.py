from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.api import app, get_service
from app.repository import InMemoryTaskRepository
from app.service import TaskService


@pytest.fixture
def client() -> Iterator[TestClient]:
    service = TaskService(InMemoryTaskRepository())
    app.dependency_overrides[get_service] = lambda: service
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_create_get_list(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Ship it"})
    assert created.status_code == 201
    task_id = created.json()["id"]
    assert client.get(f"/tasks/{task_id}").json()["title"] == "Ship it"
    assert len(client.get("/tasks").json()) == 1
    assert client.get("/tasks", params={"status": "done"}).json() == []


def test_validation_and_not_found(client: TestClient) -> None:
    assert client.post("/tasks", json={"title": "  "}).status_code == 422
    assert client.get("/tasks/999").status_code == 404
    assert client.patch("/tasks/999/status", json={"status": "done"}).status_code == 404
    assert client.delete("/tasks/999").status_code == 404


def test_status_transitions(client: TestClient) -> None:
    task_id = client.post("/tasks", json={"title": "a"}).json()["id"]
    done = client.patch(f"/tasks/{task_id}/status", json={"status": "done"})
    assert done.json()["status"] == "done"
    back = client.patch(f"/tasks/{task_id}/status", json={"status": "todo"})
    assert back.status_code == 409


def test_delete(client: TestClient) -> None:
    task_id = client.post("/tasks", json={"title": "a"}).json()["id"]
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404
