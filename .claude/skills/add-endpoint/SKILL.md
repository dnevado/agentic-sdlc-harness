---
name: add-endpoint
description: Add a new REST endpoint to the task API following the project's layering, error mapping and testing rules.
---

# Add an endpoint

1. **Domain first.** If the endpoint needs a new rule or state, add it to `app/domain.py`
   with no imports from other `app` modules.
2. **Service method.** Add one method to `TaskService` in `app/service.py` that implements
   the use case. Raise `ValidationError` for bad input and let repository/domain errors
   propagate.
3. **Thin endpoint.** In `app/api.py`, add a function that:
   - takes `service: TaskService = Depends(get_service)`,
   - calls exactly one service method,
   - maps errors: `TaskNotFoundError` → 404, `ValidationError` → 422,
     `InvalidTransitionError` → 409,
   - returns a Pydantic model (`TaskOut` or a new `...Out` model).
4. **Tests.** Add service tests in `tests/test_service.py` and API tests in
   `tests/test_api.py`, covering the happy path and each error code.
5. **Check.** Run `make check`. Do not finish while it fails.

## Example: rename a task

- Service: `def rename(self, task_id: int, title: str) -> Task` that reuses the title
  validation from `create`.
- API: `PATCH /tasks/{task_id}` with body `{"title": "..."}` → 200, 404 or 422.
