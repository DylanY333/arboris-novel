# Task Closed SSOT v1 (C1–C5, by Task Type)

This document is the single source of truth for deciding whether a task is "Closed".
PM MUST use this SSOT. Manual judgement without evidence is forbidden.

Key ideas:
- Every task must satisfy C1–C5 to be Closed.
- Evidence MUST be repo-local, script-only where required.
- Tag policy SSOT: Tag MUST resolve to main HEAD commit (tag_commit == head).

---

## Task Types (SSOT)

- T0: Spec-only Delta
- T1: Implementation (Deterministic)
- T2: Governance Contract
- T3: Tooling / Gate System
- T4: Release / Freeze / Worklog
- T5: Reconciliation / Module Maps (External Memory)

---

## C1–C5 (SSOT)

C1 Scope Lock
- Definition: workspace changes are limited to TaskCard allowed files (file-level, no directory ambiguity).
- Evidence source: guard stdout MUST show file-level scope check.

C2 Evidence Pass
- Definition: the canonical repo-local guard script exits 0.
- Evidence source (mandatory):
  - bash <guard_script_path>; echo "exit=$?"
  - stdout must be verbatim and include exit=0.

C3 Main Landing
- Definition: the task result is present on main (not only on a feature branch).
- Evidence source:
  - git branch --show-current == main
  - git show --stat -1 includes the task commit OR tag points to main head.

C4 Tag Policy
- Definition: a task tag exists AND the tag's commit resolves to main HEAD.
- Evidence source:
  - git tag --list "<TASK_ID>"
  - head=$(git rev-parse --short HEAD)
  - tag_commit=$(git rev-parse --short "refs/tags/<TASK_ID>^{}")
  - Must satisfy: head == tag_commit

C5 Ledger / Traceability
- Definition: the task is recorded in the system ledger (append-only) when applicable.
- Evidence sources:
  - Release/Freeze tasks: docs/worklog/freeze_log.md contains the appended line (and it is committed)
  - Module maps: evidence snapshot appended and committed (append-only policy)
  - Governance contracts: contract doc exists on main and is referenced by the relevant prompts/docs.

---

## Closure Matrix (C1–C5 by Task Type)

### T0 Spec-only Delta
C1: Only spec file(s) + allowed guard (if in scope).
C2: Spec guard exits 0.
C3: Spec merged to main.
C4: Tag exists and tag_commit == main HEAD.
C5: If this SSOT affects execution gates, it MUST be visible to downstream (e.g., referenced in module map or required by a guard).

### T1 Implementation (Deterministic)
C1: Only runtime + tests + guard (file-level list).
C2: Impl guard exits 0 (must include: scope + deps + py_compile (if python) + targeted tests).
C3: Impl merged to main.
C4: Tag exists and tag_commit == main HEAD.
C5: If freeze_task.sh was used, freeze_log.md append MUST be committed.

### T2 Governance Contract
C1: Only docs/contract/** (+ allowed scripts if in scope).
C2: Guard exits 0 (preferred). If no guard, MUST at least have a repo-local verifier script for fences/format.
C3: On main.
C4: Tag exists and tag_commit == main HEAD (recommended).
C5: Contract must be referenced by the relevant role prompts/docs.

### T3 Tooling / Gate System
C1: Only scripts/** (+ allowed docs/contract/**).
C2: Tooling self-test must exit 0 on clean main (documented by a guard).
C3: On main.
C4: Tag exists and tag_commit == main HEAD.
C5: If it changes routing/evidence policy, the contract docs must be updated and on main.

### T4 Release / Freeze / Worklog
C1: Only scripts/release/** + docs/worklog/** (as allowed).
C2: freeze_task.sh runs successfully (exit 0) on at least one target task.
C3: On main.
C4: Tag exists and tag_commit == main HEAD.
C5: Worklog append is committed (no uncommitted ledger state).

### T5 Reconciliation / Module Maps
C1: Only docs/module_maps/** + scripts/release/append_module*_snapshot.sh.
C2: Append script exits 0 and produces properly paired fences.
C3: On main.
C4: Tag optional (not required unless policy says otherwise).
C5: Append MUST be committed immediately (append-only + reproducible workflow).

---

## PM Output Rule (Minimal)

For each task PM marks Closed, PM MUST record:
- TaskID
- Task Type (T0–T5)
- Evidence script path
- Tag name
- C1–C5: YES/NO (all MUST be YES to mark Closed)

If any C is NO:
- PM MUST mark the task as NOT CLOSED and specify which gate failed.
