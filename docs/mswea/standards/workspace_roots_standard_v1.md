# Workspace Roots Standard v1

## Canonical Roots
- CANONICAL_MSWEA_ROOT = tools/mswea
- LEGACY_HARNESS_ROOT = tools/mini-swe-agent
- Runner entrypoint (canonical): scripts/tools/mswea_runner_v2.py
- Guards canonical root: scripts/guards/

## Repo Root Forbidden Items
Repo root MUST NOT contain:
- runner/ (directory)
- guards/ (directory)
- main (file)

## Workspace Guidance
- MSWEA work (guards/tests/runner): cd repo root (git rev-parse --show-toplevel)
- Legacy harness usage only: cd tools/mini-swe-agent
- DO NOT treat src/minisweagent as a workspace root; it is a package directory only.

## Nested Repo Governance
- tools/mini-swe-agent/.git MAY exist and MUST be treated as a nested repo boundary.
- Any modification under tools/mini-swe-agent/** requires explicit TaskCard scope.
- Avoid broad staging at repo root; prefer path-scoped git add.
