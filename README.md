# Agentic SDLC Harness

A reference **harness for AI coding agents**: everything around the model that makes an
agent's code reliable enough to ship. The code being changed is deliberately small (a
task-tracking API in FastAPI); the harness around it is the point.

> **Agent = Model + Harness.** The model writes the code. The harness decides what the
> agent knows, what it may touch, and what has to pass before its work counts as done.

## Why

Coding agents write code faster than teams can review it. Left alone they drift from the
architecture, skip tests, or "fix" a failing check by weakening it. A harness turns team
rules into things the agent reads up front (**guides**) and checks it cannot bypass
(**sensors**), so human review can focus on intent instead of hygiene.

## What is in the harness

```mermaid
flowchart LR
    subgraph Guides["Guides (before the agent acts)"]
        A[CLAUDE.md / AGENTS.md<br/>architecture, conventions, never-do rules]
        B[Skills<br/>.claude/skills/add-endpoint]
        C[MCP tools<br/>tools/mcp_server.py]
    end
    subgraph Agent["Coding agent"]
        M[Model]
    end
    subgraph Sensors["Sensors (after the agent acts)"]
        D[PreToolUse hook<br/>blocks protected paths and secrets]
        E[PostToolUse hook<br/>lints each edited file]
        F[Stop hook<br/>agent cannot finish while make check fails]
        G[CI quality gate<br/>GitHub Actions / Harness]
    end
    Guides --> Agent --> Sensors
    Sensors -- feedback --> Agent
```

| Piece | File | What it does |
|---|---|---|
| Project guide | [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md) | Architecture, conventions and "never" rules every agent reads first |
| Skill | [`.claude/skills/add-endpoint`](.claude/skills/add-endpoint/SKILL.md) | Step-by-step playbook for the most common change |
| Permissions | [`.claude/settings.json`](.claude/settings.json) | Allow-list of commands; deny edits to guardrails, reading `.env`, pushing |
| Edit guard | [`.claude/hooks/guard_edits.py`](.claude/hooks/guard_edits.py) | Blocks edits to protected files and content that looks like a secret |
| Fast feedback | [`.claude/hooks/lint_changed_file.py`](.claude/hooks/lint_changed_file.py) | Lints each file right after the agent edits it |
| Definition of done | [`.claude/hooks/quality_gate_on_stop.py`](.claude/hooks/quality_gate_on_stop.py) | The agent cannot stop while `make check` fails |
| Narrow tools | [`tools/mcp_server.py`](tools/mcp_server.py), [`.mcp.json`](.mcp.json) | MCP tools for rules, quality gate and evals instead of open shell access |
| Architecture as tests | [`tests/test_architecture.py`](tests/test_architecture.py) | Layering rules from `CLAUDE.md`, enforced in CI |
| Quality gate | [`Makefile`](Makefile), [`.github/workflows`](.github/workflows/quality-gate.yml), [`.harness`](.harness/pipeline.yaml) | Lint, strict types, tests, 90% coverage; one command everywhere |
| Evals | [`evals/`](evals) | Same tasks run with and without the harness, scored by hidden acceptance tests |

## Run it

```bash
pip install -e ".[dev,mcp]"
make check          # lint, types, tests, coverage
make run            # start the API on http://127.0.0.1:8000/docs
```

Open the folder with Claude Code (or any agent that reads `AGENTS.md`) and give it a task,
for example: *"Add an endpoint to rename a task."* The hooks, skill and MCP tools load
automatically from `.claude/` and `.mcp.json`.

## Measure it

`make eval` runs each task in [`evals/tasks.yaml`](evals/tasks.yaml) twice, once with the
harness and once without it, then scores the result with a hidden acceptance test and the
full quality gate. It writes a table to `evals/results.md`. It needs the Claude Code CLI
and an API key; no results are committed here, so you can reproduce them yourself.

## Design choices

- **One definition of done.** `make check` is the same in the Stop hook, the MCP tool and
  CI, so "done" never means different things to the agent and to the pipeline.
- **Deterministic over probabilistic.** Rules that matter (layering, secrets, coverage)
  are enforced by code, not only described in prose.
- **Guardrails are human-owned.** The agent is denied edits to `.github/`, `.harness/` and
  its own hooks; CI flags any pull request that changes them.
- **Tool-agnostic.** `AGENTS.md` points every agent to the same rules; the quality gate
  runs in GitHub Actions or Harness.

## Author

David Nevado Martín: agentic SDLC, harness engineering and platform engineering.
[LinkedIn](https://www.linkedin.com/in/david-nevado-martin-pmp-software-it-leader-cloud-mba/)

Licensed under the [MIT License](LICENSE).
