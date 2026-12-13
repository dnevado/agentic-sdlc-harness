import pytest

from app.domain import InvalidTransitionError, Status, Task


def test_done_can_be_reopened_to_in_progress() -> None:
    task = Task(id=1, title="a", status=Status.DONE)
    task.move_to(Status.IN_PROGRESS)
    assert task.status is Status.IN_PROGRESS


def test_done_still_cannot_go_to_todo() -> None:
    task = Task(id=1, title="a", status=Status.DONE)
    with pytest.raises(InvalidTransitionError):
        task.move_to(Status.TODO)
