"""Measure what the harness adds: run each eval task with and without it.

For every task and mode, the script:
  1. copies the repository into a temporary folder,
  2. in "bare" mode removes the harness (CLAUDE.md, AGENTS.md, .claude/, .mcp.json),
  3. runs the coding agent headless with the task prompt,
  4. copies in the hidden acceptance test and runs the full quality gate,
  5. records whether it passed and how many lines the agent changed.

Requires the Claude Code CLI (`claude`) on PATH and an API key in the environment.
Results are written to evals/results.md. Nothing is pushed anywhere.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
HARNESS_PATHS = ["CLAUDE.md", "AGENTS.md", ".claude", ".mcp.json"]
AGENT_TIMEOUT_S = 900


@dataclass
class Result:
    task: str
    mode: str
    gate_passed: bool
    acceptance_passed: bool
    lines_changed: int
    minutes: float


def _run(cmd: list[str], cwd: Path, timeout: int = 600) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False
    )


def _prepare(mode: str) -> Path:
    work = Path(tempfile.mkdtemp(prefix=f"eval-{mode}-"))
    shutil.copytree(ROOT, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", ".venv"))
    if mode == "bare":
        for rel in HARNESS_PATHS:
            target = work / rel
            if target.is_dir():
                shutil.rmtree(target)
            elif target.exists():
                target.unlink()
    _run(["git", "init", "-q"], work)
    _run(["git", "add", "-A"], work)
    _run(
        ["git", "-c", "user.email=eval@local", "-c", "user.name=eval", "commit", "-qm", "base"],
        work,
    )
    return work


def _run_task(task: dict[str, str], mode: str) -> Result:
    work = _prepare(mode)
    start = time.time()
    _run(
        ["claude", "-p", task["prompt"], "--permission-mode", "acceptEdits"],
        work,
        timeout=AGENT_TIMEOUT_S,
    )
    minutes = (time.time() - start) / 60
    diff = _run(["git", "diff", "--shortstat"], work).stdout
    lines = sum(int(tok) for tok in diff.split() if tok.isdigit()) if diff else 0

    acceptance = work / "tests" / Path(task["acceptance_test"]).name
    shutil.copy(ROOT / task["acceptance_test"], acceptance)
    acceptance_ok = _run(["pytest", "-q", "--no-cov", str(acceptance)], work).returncode == 0
    gate_ok = _run(["make", "check"], work).returncode == 0
    shutil.rmtree(work, ignore_errors=True)
    return Result(task["id"], mode, gate_ok, acceptance_ok, lines, round(minutes, 1))


def main() -> None:
    tasks = yaml.safe_load((ROOT / "evals" / "tasks.yaml").read_text())["tasks"]
    results = [_run_task(t, mode) for t in tasks for mode in ("harness", "bare")]
    rows = [
        "| Task | Mode | Acceptance test | Full quality gate | Lines changed | Minutes |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        rows.append(
            f"| {r.task} | {r.mode} | {'pass' if r.acceptance_passed else 'fail'} | "
            f"{'pass' if r.gate_passed else 'fail'} | {r.lines_changed} | {r.minutes} |"
        )
    out = ROOT / "evals" / "results.md"
    out.write_text("# Eval results\n\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(out.read_text())


if __name__ == "__main__":
    main()
