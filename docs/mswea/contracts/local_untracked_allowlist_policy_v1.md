# Local Untracked Allowlist Policy v1

## Scope

This policy defines the only allowed local untracked allowlist entry for v1.

## Allowed Pattern (v1)

- `.local_tools/`

## Rules

- The allowlist is implemented via `.git/info/exclude` only.
- No changes to `.gitignore` are permitted under v1.
- The allowlist must be idempotent and local-only.
- v1 does not permit additional patterns or extensions.
