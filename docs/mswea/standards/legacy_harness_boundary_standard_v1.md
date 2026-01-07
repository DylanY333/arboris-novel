# Legacy Harness Boundary Standard v1

## Boundary Intent
- tools/mswea/** is the canonical MSWEA vNext root.
- tools/mini-swe-agent/** is the legacy harness and nested repo boundary.

## Default Rule (MUST)
- tools/mini-swe-agent/** is READ-ONLY by default.
- No changes under tools/mini-swe-agent/** unless a TaskCard explicitly allows it.

## What Counts as Change (MUST)
- Tracked changes reported by git status.
- Untracked files or directories under tools/mini-swe-agent/**.

## Exception Mechanism (MUST)
- Changes are allowed only when a TaskCard scope explicitly includes tools/mini-swe-agent/**.
- For governance checks, the explicit override is:
  - MSWEA_ALLOW_LEGACY_HARNESS_CHANGES=1
- Default is 0 (disallow).

## Nested Repo Note (MUST)
- tools/mini-swe-agent/.git MAY exist and MUST be treated as a nested repo boundary.
- Guidance: avoid broad staging at repo root; prefer path-scoped git add.

## Artifacts Note (MUST)
- tools/mini-swe-agent/artifacts/** and tools/mini-swe-agent/.mswea/** are legacy outputs.
- Keep them isolated; do not move these into canonical MSWEA artifacts/.
