#!/usr/bin/env python3
"""
Pre-edit hook — runs BEFORE Claude Code writes or edits a file.
Blocks the edit if secrets / API keys are detected in the proposed content.

Claude Code passes the tool input as JSON on stdin.
Exit code 0 = allow.  Exit code 2 = block (message shown to Claude).
"""

import json
import re
import sys

# Patterns that signal a hard-coded secret
SECRET_PATTERNS = [
    (r'(?i)(api[_-]?key|secret|password|token|auth)\s*[=:]\s*["\'](?!your-|<|{|\$)', "Possible hardcoded secret"),
    (r'(?i)bearer\s+[a-z0-9\-_\.]{20,}', "Possible hardcoded Bearer token"),
    (r'(?i)aws_secret_access_key\s*=', "AWS secret key"),
    (r'(?i)-----BEGIN (RSA|EC|OPENSSH) PRIVATE KEY-----', "Private key material"),
]

def check_content(content: str) -> list[str]:
    findings = []
    for pattern, label in SECRET_PATTERNS:
        if re.search(pattern, content):
            findings.append(label)
    return findings


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)  # not JSON – allow

    # Claude Code passes the new file content under different keys depending
    # on the tool: "new_string", "content", or "new_content".
    content = (
        payload.get("new_string")
        or payload.get("content")
        or payload.get("new_content")
        or ""
    )

    findings = check_content(content)
    if findings:
        msg = (
            "PRE-EDIT HOOK BLOCKED: Possible secret(s) detected in the proposed change:\n"
            + "\n".join(f"  • {f}" for f in findings)
            + "\nRemove hardcoded secrets and use environment variables or appsettings instead."
        )
        # Claude Code reads blocking message from stdout when exit code is 2.
        print(msg)
        sys.stdout.flush()
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
