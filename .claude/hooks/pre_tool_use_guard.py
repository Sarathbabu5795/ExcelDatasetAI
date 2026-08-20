#!/usr/bin/env python3
"""PreToolUse hook: block hardcoded secrets and non-Excel/PDF file writes.

Reads the tool-call JSON from stdin (Claude Code hook contract). Exits 2 to block the
tool call (message goes to stderr), 0 to allow it.
"""
import json
import re
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

SECRET_PATTERNS = [
    re.compile(r"sk-ant-[a-zA-Z0-9_-]{10,}"),
    re.compile(r"sk-or-v1-[a-zA-Z0-9]{10,}"),
    re.compile(r"(api[_-]?key|secret|token)\s*[=:]\s*[\"'][a-zA-Z0-9_\-]{12,}[\"']", re.IGNORECASE),
]

ALLOWED_DATA_EXTENSIONS = {".xlsx", ".xls", ".pdf", ".json", ".jsonl", ".gitkeep"}


def _extract_content(tool_input: dict) -> str:
    return "".join(
        str(tool_input.get(k, "")) for k in ("content", "new_string", "new_source")
    )


def main() -> None:
    payload = json.load(sys.stdin)
    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input", {}) or {}

    if tool_name in ("Write", "Edit", "NotebookEdit"):
        content = _extract_content(tool_input)
        for pattern in SECRET_PATTERNS:
            if pattern.search(content):
                print(
                    "Blocked: content appears to contain a hardcoded API key/secret. "
                    "Use an environment variable via src/config.py instead.",
                    file=sys.stderr,
                )
                sys.exit(2)

    if tool_name == "Write":
        path = Path(tool_input.get("file_path", ""))
        if DATA_DIR in path.parents:
            suffix = path.suffix.lower()
            if suffix and suffix not in ALLOWED_DATA_EXTENSIONS:
                print(
                    f"Blocked: writing '{suffix}' files into data/ is not supported "
                    "(only Excel/PDF/log files belong there).",
                    file=sys.stderr,
                )
                sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
