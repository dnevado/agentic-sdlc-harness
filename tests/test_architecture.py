"""Architecture fitness tests.

These are "sensors" in the harness: they turn the layering rules in CLAUDE.md into
checks that fail CI, so an agent cannot quietly break the architecture.
"""

import ast
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "app"

# module -> app modules it must NOT import
FORBIDDEN: dict[str, set[str]] = {
    "domain": {"app.repository", "app.service", "app.api"},
    "repository": {"app.service", "app.api"},
    "service": {"app.api"},
}


def _app_imports(module: str) -> set[str]:
    tree = ast.parse((APP / f"{module}.py").read_text())
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("app"):
            found.add(node.module)
        elif isinstance(node, ast.Import):
            found.update(a.name for a in node.names if a.name.startswith("app"))
    return found


@pytest.mark.parametrize("module", sorted(FORBIDDEN))
def test_layering(module: str) -> None:
    illegal = _app_imports(module) & FORBIDDEN[module]
    assert not illegal, f"app/{module}.py must not import {sorted(illegal)} (see CLAUDE.md)"


def test_api_does_not_touch_storage_directly() -> None:
    source = (APP / "api.py").read_text()
    assert "._tasks" not in source, "The API layer must go through TaskService"
