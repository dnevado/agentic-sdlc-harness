"""PreToolUse hook: block edits to protected paths and content that looks like a secret.

Claude Code sends the tool call as JSON on stdin. Exiting with code 2 blocks the call and
sends the message on stderr back to the agent, so it can correct itself.
"""

from __future__ import annotations

import json
import re
import sys

PROTECTED = (".github/", ".harness/", ".claude/settings.json", ".claude/hooks/", ".env")

SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),  # AWS access key id
    re.compile(r"ghp_[A-Za-z0-9]{36}"),  # GitHub personal access token
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),  # common API key prefix
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)(password|secret|api_key)\s*=\s*['\"][^'\"]{8,}['\"]"),
]


def main() -> int:
    payload = json.load(sys.stdin)
    tool_input = payload.get("tool_input", {})
    path = str(tool_input.get("file_path", ""))

    for protected in PROTECTED:
        if protected in path.replace("\\", "/"):
            print(
                f"Blocked: {path} is a protected harness file. "
                "Changes to guardrails go through a human (see CLAUDE.md).",
                file=sys.stderr,
            )
            return 2

    text = " ".join(str(tool_input.get(key, "")) for key in ("content", "new_string", "edits"))
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            print(
                "Blocked: the change looks like it contains a secret. "
                "Read it from configuration or an environment variable instead.",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
