Generate a conventional commit message for the current staged changes.

Steps:

1. Run `git diff --cached --stat` to see what files changed.
2. Run `git diff --cached` to read the actual diffs.
3. Pick the appropriate type: feat | fix | docs | style | refactor | test | chore
4. Write a concise subject line (≤72 chars) in the format: `type(scope): description`
5. Add a short body if the change needs explanation.
6. Output only the final commit message — no extra commentary.
