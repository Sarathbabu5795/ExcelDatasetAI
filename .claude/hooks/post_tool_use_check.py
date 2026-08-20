#!/usr/bin/env python3
"""PostToolUse hook: after edits under src/, run pytest so regressions surface immediately.

Non-blocking by design (exit 0 always) — failures are printed to stderr for visibility
without preventing the edit that already happened.
"""
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    payload = json.load(sys.stdin)
    tool_input = payload.get("tool_input", {}) or {}
    path = tool_input.get("file_path", "")

    if not path or "src/" not in path.replace("\\", "/"):
        sys.exit(0)

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode != 0:
        print("pytest failed after this edit:\n" + result.stdout[-2000:], file=sys.stderr)

    sys.exit(0)


if __name__ == "__main__":
    main()
