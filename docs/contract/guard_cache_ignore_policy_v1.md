# Guard Cache Ignore Policy v1 (SSOT, READ-ONLY)

## Scope
- All new guard scripts MUST honor this ignore list for scope checks.

## Ignore List (MUST)
Guard scope checks MUST ignore the following paths:
- .git/
- .venv/
- __pycache__/
- .pytest_cache/
- .mypy_cache/
- .DS_Store

## Enforcement
- New guard scripts MUST reference this policy and MUST NOT redefine the ignore list locally.
