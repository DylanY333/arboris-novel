# Gate Routing SSOT v1 (Return-to-which-layer)
ASCII-only. Repo-local. SSOT.

Applies to:
- Reviewer verdicts
- Guard script failures
- Preflight failures (Codex/Builder/Architect)

Principle:
- Route based on the smallest owner who can fix it WITHOUT guessing and WITHOUT scope expansion.
- System-level failures are GX and route to Human(Environment) unless explicitly guard portability/policy.

## Canonical Flow (roles)
1) Architect -> issues TaskCard (No guessing; scope locked)
2) Builder(ChatGPT) -> converts TaskCard into Codex prompt + evidence script plan
3) Codex(VSCode) -> edits files within scope
4) Reviewer -> PASS/FAIL with category
5) PM -> records decision + APPLY candidates; Architect issues next TaskCard

## Return Routing Table (SSOT)
- G0 (Workspace Hygiene) -> return to Human + Builder
- G1 (Scope Lock) -> return to Architect (scope) OR Builder/Codex (scope guard bug) depending on source
- G2 (SSOT / Spec Silence) -> return to Architect (Spec Delta / deps freeze)
- G3 (Evidence Chain) -> return to Builder (script-only stdout + reply template)
- G4 (Validation Termination) -> return to Architect (canonical validation SSOT) or Builder (guard uses wrong command)
- G5 (Runtime/Test Fail within scope) -> return to Codex (fix code/tests within allowed files)
- GX-01 (Git/FS permissions) -> return to Human(Environment)
- GX-02 (Shell mismatch) -> return to Builder + Human(Environment)
- GX-03 (Toolchain missing) -> return to Human(Environment)
- GX-04 (Repo policy drift: tag/worklog) -> return to PM + Builder
- GX-05 (Global addopts/coverage) -> return to Architect (test strategy SSOT) + Builder (guard)

## Required Output (router)
router MUST output:
- gate=<GateID>
- owner=<Owner>
- next=<NextAction>
- task_type=<SpecDelta|ImplFix|ToolingFix|EnvFix|PMDecision>
