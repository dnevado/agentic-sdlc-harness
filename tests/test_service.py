import pytest

from app.domain import InvalidTransitionError, Status
from app.repository import InMemoryTaskRepository, TaskNotFoundError
from app.service import MAX_TITLE_LENGTH, TaskService, ValidationError


@pytest.fixture
def service() -> TaskService:
    return TaskService(InMemoryTaskRepository())


def test_create_trims_title(service: TaskService) -> None:
    task = service.create("  Write the harness  ")
    assert task.title == "Write the harness"
    assert task.status is Status.TODO


@pytest.mark.parametrize("title", ["", "   "])
def test_create_rejects_empty_title(service: TaskService, title: str) -> None:
    with pytest.raises(ValidationError):
        service.create(title)


def test_create_rejects_long_title(service: TaskService) -> None:
    with pytest.raises(ValidationError):
        service.create("x" * (MAX_TITLE_LENGTH + 1))


def test_list_filters_by_status(service: TaskService) -> None:
    a = service.create("a")
    service.create("b")
    service.change_status(a.id, Status.DONE)
    assert [t.title for t in service.list(Status.DONE)] == ["a"]
    assert [t.title for t in service.list()] == ["a", "b"]


def test_done_cannot_go_back(service: TaskService) -> None:
    task = service.create("a")
    service.change_status(task.id, Status.DONE)
    with pytest.raises(InvalidTransitionError):
        service.change_status(task.id, Status.TODO)


def test_same_status_is_a_no_op(service: TaskService) -> None:
    task = service.create("a")
    assert service.change_status(task.id, Status.TODO).status is Status.TODO


def test_delete_and_get_missing(service: TaskService) -> None:
    task = service.create("a")
    service.delete(task.id)
    with pytest.raises(TaskNotFoundError):
        service.get(task.id)
    with pytest.raises(TaskNotFoundError):
        service.delete(task.id)
