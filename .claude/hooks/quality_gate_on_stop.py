"""Stop hook: the agent may not finish while the quality gate fails.

Runs `make check`. If it fails, exit code 2 keeps the agent working and shows it the
failure. `stop_hook_active` prevents an endless loop when the agent cannot fix it.
"""

from __future__ import annotations

import json
import subprocess
import sys


def main() -> int:
    payload = json.load(sys.stdin)
    if payload.get("stop_hook_active"):
        return 0
    result = subprocess.run(  # noqa: S603
        ["make", "check"],  # noqa: S607
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        tail = (result.stdout + result.stderr)[-3000:]
        print(f"The quality gate failed. Fix it before finishing:\n{tail}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
