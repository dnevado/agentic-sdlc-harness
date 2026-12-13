.PHONY: install lint types test check run eval

install:
	pip install -e ".[dev,mcp]"

lint:
	ruff check .
	ruff format --check .

types:
	mypy

test:
	pytest -q

# The quality gate: the same command runs in the Stop hook, the MCP tool and CI.
check: lint types test

run:
	uvicorn app.api:app --reload

# Runs the eval tasks with and without the harness (requires the Claude Code CLI).
eval:
	python3 evals/run_evals.py
