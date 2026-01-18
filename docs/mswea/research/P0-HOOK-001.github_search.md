## Queries
- "git hooks install script" template pre-commit pre-push
- "idempotent git hooks installer" compare checksum
- "pre-commit pre-push hook executable bit" chmod +x hook file

## Repos (>=3)
Repo: pre-commit/pre-commit
Key files: README.rst
Adopted: Hook template layout and install guidance informed the hook template structure in P0-HOOK-001.

Repo: lefthook/lefthook
Key files: docs/configuration.md
Adopted: Install strategy for hook bootstrap flow influenced the P0-HOOK-001 installer flow.

Repo: husky/husky
Key files: docs/how-to.md
Adopted: Exec-bit handling practices for hooks were applied to ensure installed hooks are executable in P0-HOOK-001.

Repo: evilmartians/lefthook
Key files:
- docs/usage.md
Adopted: Idempotency expectations inspired the checksum re-run validation in P0-HOOK-001.

## Notes
- Focused on hook template structure, installer flow, idempotency checks, and exec-bit handling.
