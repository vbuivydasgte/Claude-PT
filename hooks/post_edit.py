#!/usr/bin/env python3
"""
Post-edit hook — runs AFTER Claude Code writes or edits a file.
For Python files: runs ruff (lint) and black (format check).
For Python test files: runs pytest on the changed file.

Claude Code passes the tool result as JSON on stdin.
Exit code 0 = success (even with lint warnings).
"""

import json
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str]) -> tuple[int, str]:
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = (result.stdout + result.stderr).strip()
    return result.returncode, output


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    # Extract the file path that was just edited
    file_path = payload.get("path") or payload.get("file_path") or ""
    if not file_path:
        sys.exit(0)

    path = Path(file_path)
    if not path.exists() or path.suffix != ".py":
        sys.exit(0)  # Only run checks on Python files

    messages = []

    # ── ruff lint ──────────────────────────────────────────────────────────────
    code, out = run(["ruff", "check", str(path)])
    if out:
        messages.append(f"[ruff]\n{out}")

    # ── black format check ─────────────────────────────────────────────────────
    code, out = run(["black", "--check", "--quiet", str(path)])
    if code != 0 and out:
        messages.append(f"[black] File is not formatted:\n{out}")

    # ── pytest (test files only) ───────────────────────────────────────────────
    if "test" in path.name.lower():
        code, out = run(["pytest", str(path), "-v", "--tb=short"])
        messages.append(f"[pytest]\n{out}")

    if messages:
        print("POST-EDIT HOOK OUTPUT:\n" + "\n\n".join(messages), file=sys.stderr)

    sys.exit(0)  # Always allow – hooks are advisory for Python checks


if __name__ == "__main__":
    main()
