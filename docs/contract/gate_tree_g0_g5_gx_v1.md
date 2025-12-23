# Gate Tree SSOT v1 (G0–G5 + GX)
ASCII-only. Repo-local. Contract-level SSOT.

Goal:
- Classify failures deterministically into a GateID.
- Provide a single, fixed fallback owner ("return to which layer").
- Keep "system-level" issues out of Spec/Scope/Silence buckets (use GX).

## Terms
- GateID: one of G0,G1,G2,G3,G4,G5,GX-01..GX-05
- Owner (fallback): Architect | Builder(ChatGPT) | Codex(VSCode) | Reviewer | PM | Human(Environment)
- Action: STOP message or next-task type

## Core Gate Tree
### G0 — Workspace Hygiene
Trigger:
- working tree dirty outside TaskCard allowed files
- untracked artifacts outside allowed files
- mixed state across branches for same TaskID
Owner: Human(Environment) + Builder(ChatGPT)
Action:
- Builder STOP — Workspace not clean — isolate this TaskID on a clean branch.

### G1 — Scope Lock
Trigger:
- scope contains directories instead of file paths
- files touched outside allowed list
- guard scope check lists dirs (cannot prove exact file set)
Owner: Architect (TaskCard) + Builder (guard mechanics)
Action:
- If TaskCard not file-locked -> return Architect
- If guard incorrectly checks scope -> return Builder/Codex (within allowed scripts)

### G2 — SSOT / Spec Silence (rg-hittable)
Trigger:
- required SSOT file missing
- SSOT exists but empty / no key:value lines / missing required tokens
- "optional dependency" or "if exists then..." ambiguity
Owner: Architect
Action:
- Architect must issue Spec Delta / CanonicalPaths / Dependencies freeze.
STOP string:
- BUILDER STOP — Spec Silence — Architect Spec Delta Required

### G3 — Evidence Chain (Script-only)
Trigger:
- no repo-local executable script used as evidence
- stdout is mixed/edited/non-verbatim
- missing "exit=$?" proof
Owner: Builder
Action:
- Resubmit using exactly one repo-local .sh + verbatim stdout + exit code.

### G4 — Determinism / Validation Termination
Trigger:
- validation hangs/spinner/interactive
- command differs from SSOT canonical (drift)
Owner: Architect (canonical validation) + Builder (guard)
Action:
- If canonical command unstable -> Architect must update SSOT/tooling
- Otherwise Builder fixes guard to use canonical wrapper

### G5 — Runtime/Test Fail within Scope
Trigger:
- py_compile error
- import path error
- pytest failures for scoped/targeted tests
Owner: Codex (implementation) or Builder (test import wiring) inside allowed files
Action:
- Fix within scope, rerun same guard, resubmit.

## System-level Gates (GX) — NOT Spec/Scope/Silence
These are "environment/repo policy/toolchain" failures; do NOT misroute to Architect SSOT.

### GX-01 — Git/Filesystem Permissions
Trigger keywords:
- "index.lock: Operation not permitted"
- "cannot create .git/*lock"
Owner: Human(Environment)
Action:
- Fix .git permissions/ownership; then rerun.

### GX-02 — Shell Mismatch / Missing Bash Features
Trigger keywords:
- "mapfile: command not found"
- running under zsh/sh when bash required
Owner: Builder (guard portability) + Human(Environment)
Action:
- Make guards bash-only (shebang + enforce bash), avoid mapfile, or explicitly run `bash`.

### GX-03 — Toolchain Missing
Trigger keywords:
- "rg: command not found"
- "pytest: command not found"
- "openspec: command not found"
Owner: Human(Environment)
Action:
- Install/ensure PATH; then rerun.

### GX-04 — Repo Policy Drift (Tag/Worklog rules)
Trigger:
- tag not pointing to HEAD (policy: tag->HEAD = YES)
- worklog uncommitted makes main dirty after freeze
Owner: Builder/PM (process) + Human(Environment)
Action:
- Enforce tag->HEAD rule and worklog commit rule.

### GX-05 — Global Test Addopts / Coverage Pollution
Trigger:
- repo-wide fail-under breaks targeted tests
- addopts injected unexpectedly
Owner: Architect (test strategy SSOT) + Builder (guard)
Action:
- Use targeted pytest with `-o addopts=` only if TaskCard permits; otherwise update SSOT.

## Fallback Routing Table (single source)
- G0 -> Human + Builder
- G1 -> Architect if scope not file-locked, else Builder/Codex
- G2 -> Architect
- G3 -> Builder
- G4 -> Architect if canonical validation unstable, else Builder
- G5 -> Codex (implementation) unless it's guard wiring (then Builder)
- GX-* -> Human(Environment) unless explicitly guard portability (GX-02) or policy (GX-04)

