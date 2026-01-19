# Exec-Bit Policy SSOT v1

## Hard Rules (MUST)

- scripts/guards/*.sh in staged changes MUST be mode 100755 (executable).
- The check MUST use only staged content.
- If any staged guard is not executable, the gate MUST fail.

## Fix Commands

- Primary: git update-index --chmod=+x <file>
- Fallback: chmod +x <file> && git add <file>

## Exceptions

- None. Exceptions are not allowed.
