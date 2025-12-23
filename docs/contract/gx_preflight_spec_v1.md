# GX Preflight Spec v1 (SSOT, ASCII-only)

Purpose:
- GX covers system-level failures that must NOT be misrouted as G0-G5.
- Each GX script is repo-local, runnable, deterministic, and prints a 4-line routing block.

Contract (output MUST be exactly 4 lines on failure OR success):
gate=<GX-ID>
owner=<Human(Environment)|Builder|Architect|PM|Reviewer|Tooling>
next=<ONE line next action>
task_type=<EnvFix|ToolingFix|PolicyFix|CIConfigFix>

Exit code:
- exit=0 means "no issue detected for that GX"
- exit=1 means "GX issue detected" (and the 4 lines describe routing)

GX set:
- GX-01 Git/FS locks & permissions (.git/index.lock, writable)
- GX-02 Shell mismatch (bash-only, bash availability/version, guard portability)
- GX-03 Tooling missing (rg/pytest/python/openspec presence)
- GX-04 Repo policy drift (tag==HEAD SSOT, worklog cleanliness, ignore list drift marker)
- GX-05 Pytest/addopts/coverage pollution (PYTEST_ADDOPTS / pytest.ini addopts / coverage gates)

Normalization:
- Scripts MUST use /usr/bin/env bash
- Scripts MUST NOT require mapfile
- Scripts MUST NOT print extra prose on success/failure beyond the 4-line block + optional "OK:" lines
