from fastapi.testclient import TestClient

from app.api import app, get_service
from app.repository import InMemoryTaskRepository
from app.service import TaskService


def _client() -> TestClient:
    service = TaskService(InMemoryTaskRepository())
    app.dependency_overrides[get_service] = lambda: service
    return TestClient(app)


def test_rename() -> None:
    client = _client()
    task_id = client.post("/tasks", json={"title": "old"}).json()["id"]
    renamed = client.patch(f"/tasks/{task_id}", json={"title": "  new  "})
    assert renamed.status_code == 200
    assert renamed.json()["title"] == "new"
    assert client.patch(f"/tasks/{task_id}", json={"title": " "}).status_code == 422
    assert client.patch("/tasks/999", json={"title": "x"}).status_code == 404
    app.dependency_overrides.clear()
