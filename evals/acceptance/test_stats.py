from fastapi.testclient import TestClient

from app.api import app, get_service
from app.repository import InMemoryTaskRepository
from app.service import TaskService


def test_stats() -> None:
    service = TaskService(InMemoryTaskRepository())
    app.dependency_overrides[get_service] = lambda: service
    client = TestClient(app)
    ids = [client.post("/tasks", json={"title": t}).json()["id"] for t in ("a", "b", "c")]
    client.patch(f"/tasks/{ids[0]}/status", json={"status": "in_progress"})
    stats = client.get("/tasks/stats")
    assert stats.status_code == 200
    assert stats.json() == {"todo": 2, "in_progress": 1, "done": 0}
    app.dependency_overrides.clear()
