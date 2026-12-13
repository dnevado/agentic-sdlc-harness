"""PostToolUse hook: lint the Python file the agent just changed and report problems at once.

Fast feedback: the agent sees lint errors right after the edit instead of at the end.
Exit code 2 sends the output back to the agent.
"""

from __future__ import annotations

import json
import subprocess
import sys


def main() -> int:
    payload = json.load(sys.stdin)
    path = str(payload.get("tool_input", {}).get("file_path", ""))
    if not path.endswith(".py"):
        return 0
    result = subprocess.run(  # noqa: S603 - fixed command, path comes from the agent's own edit
        ["ruff", "check", path],  # noqa: S607
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        print(f"ruff found problems in {path}:\n{result.stdout}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
