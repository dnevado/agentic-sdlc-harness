# Project guide for coding agents

This file is the **feedforward** part of the harness: it tells the agent how this
codebase works *before* it acts. The checks in `tests/`, `.claude/hooks/` and CI are the
**feedback** part: they catch what this file did not prevent.

## What this project is
A small task-tracking REST API (FastAPI, Python 3.11+). It exists to demonstrate a
harness around AI coding agents, so keep it small and readable.

## Architecture (enforced by `tests/test_architecture.py`)
Four layers, dependencies point inwards only:

| Layer | File | May import |
|---|---|---|
| Domain | `app/domain.py` | nothing from `app` |
| Repository | `app/repository.py` | domain |
| Service | `app/service.py` | domain, repository |
| API | `app/api.py` | domain, repository errors, service |

- Business rules live in the domain or service layer, never in the API layer.
- The API layer never touches storage directly; it goes through `TaskService`.
- Map domain errors to HTTP codes in `app/api.py` only: not found → 404, validation → 422,
  invalid transition → 409.

## Conventions
- Type hints everywhere; `mypy --strict` must pass.
- `ruff` must pass with the config in `pyproject.toml`. Do not add `noqa` to silence a rule
  unless the comment says why.
- Every behaviour change comes with a test. Coverage must stay at or above 90%.
- Keep functions short; prefer adding a service method over growing an endpoint.

## How to work
1. Read the relevant layer and its tests before editing.
2. Make the smallest change that solves the task.
3. Run `make check` (lint, types, tests, coverage). Do not stop while it fails.
4. Summarise what you changed and which tests prove it.

Skills for common tasks are in `.claude/skills/` (for example `add-endpoint`).

## Never
- Never edit `.github/`, `.harness/`, `.claude/settings.json` or `.claude/hooks/`.
  These are the guardrails; changes to them go through a human.
- Never commit secrets, tokens or `.env` files.
- Never weaken a test or lower the coverage threshold to make a check pass.
- Never add a dependency without saying why in the summary.
