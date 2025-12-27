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
- data/snapshots/** (runtime snapshot artifacts only)

## Constraints (MUST)
- The ignore list is ONLY for runtime artifact files produced during P0 E2E runs.
- data/snapshots/** MUST NOT be used to bypass source changes in scripts/, backend/, or frontend/.
- data/** MUST NOT be ignored wholesale (only data/snapshots/** is allowed).

## Enforcement
- New guard scripts MUST reference this policy and MUST NOT redefine the ignore list locally.
