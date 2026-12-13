"""Domain layer: entities and rules. Imports nothing from the other layers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


class Status(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


# Allowed status transitions. Moving backwards from DONE is not allowed.
TRANSITIONS: dict[Status, set[Status]] = {
    Status.TODO: {Status.IN_PROGRESS, Status.DONE},
    Status.IN_PROGRESS: {Status.TODO, Status.DONE},
    Status.DONE: set(),
}


class InvalidTransitionError(ValueError):
    """Raised when a task is moved to a status that its current status does not allow."""


@dataclass
class Task:
    id: int
    title: str
    status: Status = Status.TODO
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def move_to(self, new_status: Status) -> None:
        if new_status == self.status:
            return
        if new_status not in TRANSITIONS[self.status]:
            raise InvalidTransitionError(f"Cannot move task from {self.status} to {new_status}")
        self.status = new_status
