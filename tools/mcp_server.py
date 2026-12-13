"""A small MCP server that gives coding agents approved, project-specific tools.

Instead of letting the agent run arbitrary shell commands, the harness exposes a few
narrow tools: read the architecture rules, run the quality gate, list the eval tasks.
Run with: python3 tools/mcp_server.py   (requires `pip install "mcp>=2"`)
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from mcp.server.mcpserver import MCPServer

ROOT = Path(__file__).resolve().parents[1]
mcp = MCPServer("project-harness")


@mcp.tool()
def architecture_rules() -> str:
    """Return the project's architecture and convention rules (the CLAUDE.md file)."""
    return (ROOT / "CLAUDE.md").read_text(encoding="utf-8")


@mcp.tool()
def run_quality_gate() -> str:
    """Run lint, type checks, tests and coverage. Returns PASS or FAIL with the output tail."""
    result = subprocess.run(
        ["make", "check"], cwd=ROOT, capture_output=True, text=True, check=False
    )
    status = "PASS" if result.returncode == 0 else "FAIL"
    return f"{status}\n{(result.stdout + result.stderr)[-4000:]}"


@mcp.tool()
def list_eval_tasks() -> str:
    """Return the evaluation tasks used to measure the harness."""
    return (ROOT / "evals" / "tasks.yaml").read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run()
