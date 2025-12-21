# 🧱 External Memory Reconciliation — Module 6 (PromptEngine) v1

This document is an external memory reconciliation artifact for Module 6.
It merges:
1) User-maintained Module 6 backup (authoritative baseline)
2) Repo-verified reality (tags / guards / commits) — to be filled by evidence
3) PM / Architect corrections discovered during execution — to be filled by evidence

Rules:
- This file preserves baseline semantics.
- Corrections MUST be backed by repo evidence (tag/guard/commit) before upgrading status.
- If reality changes, create module6_promptengine_reconciliation_v2.md (do not rewrite v1).

---

## 1) Authoritative Baseline (User Backup)

### Module 6 — PromptEngine Layer
Goal:
- Transform payload_v3 + Writing Knowledge Library + Evaluator signals
  into multi-block prompts (controllable / versioned / debuggable).

#### P1 — Prompt Registry
- NS-PE-001 Prompt Registry (220 prompts modularization) (Done)
  - Note: lacks formal Spec (schema/family/slots/version definitions).
- NS-PE-001-Spec Prompt Registry Spec v1 (Backlog)
- NS-PE-001-Import Prompt Registry Importer (Backlog)

#### P2 — Param Resolver
- NS-PE-002 Prompt Param Resolver v1 (Done)
- NS-PE-002-Spec Param Resolver Spec v1 (Backlog)

#### P3 — Prompt Orchestrator
- NS-PE-010 StoryEngine Prompt Orchestration Spec (Backlog)
- NS-PE-010-Impl StoryEngine Prompt Orchestrator v1 (Backlog)

#### P4 — Debug / Versioning / Safety
- NS-PE-003 Prompt Versioning (Backlog)
- NS-PE-004 Prompt Debug View (Backlog)
- NS-PE-005 Prompt Safety Boundary Spec (Backlog / Optional)

#### Priority (v5)
1. NS-PE-010 (Spec)
2. NS-PE-010-Impl
3. NS-PE-001-Spec
4. NS-PE-002-Spec
5. NS-PE-003
6. NS-PE-004
7. NS-PE-001-Import

---

## 2) Repo-Verified Reality (Corrections from Evidence)

Status: PARTIALLY RECONCILED (evidence incomplete)

Evidence snapshot (from main, 2025-12-21):
- Tags (NS-PE-*): NONE
- Guard scripts (scripts/guards/ns_pe_*): NONE
- Commits mentioning PromptEngine/NS-PE:
  - dddf8cf docs: finalize SSOT for NS-PE-GOLDEN-001 (PromptEngine Golden v1)

Implication:
- Baseline tasks (NS-PE-001 / NS-PE-002 / NS-PE-010 etc.) cannot be promoted/demoted using repo evidence yet (no tags/guards found).
- Repo shows an additional task not present in baseline: NS-PE-GOLDEN-001.
  This is "commit-only evidence" until a tag + guard entrypoint exists.


When reconciling, only promote a task status if BOTH are true:
- A tag exists on main (e.g., NS-PE-XXX-Impl-vY)
- A guard script exists and passes on main (script-only evidence)

Evidence collection commands (run on main):
- git tag --list "NS-PE-*"
- git log --oneline --decorate -n 200 | rg -n "NS-PE-|PromptEngine|prompt_engine"
- find scripts/guards -maxdepth 1 -type f -name "ns_pe_*" -print
- (Optional) bash scripts/guards/<guard>.sh; echo "exit=$?"

Corrections to record here:
- Promote baseline Done/Backlog only if proven by the above evidence.

---

## 3) Reconciled Status Table (SSOT after evidence)

| Track | Task | Baseline | Repo | Final |
|------|------|----------|------|-------|
| P1 | NS-PE-001 | Done | TBD | TBD |
| P1 | NS-PE-001-Spec | Backlog | TBD | TBD |
| P1 | NS-PE-001-Import | Backlog | TBD | TBD |
| P2 | NS-PE-002 | Done | TBD | TBD |
| P2 | NS-PE-002-Spec | Backlog | TBD | TBD |
| P3 | NS-PE-010 | Backlog | TBD | TBD |
| P3 | NS-PE-010-Impl | Backlog | TBD | TBD |
| P4 | NS-PE-003 | Backlog | TBD | TBD |
| P4 | NS-PE-004 | Backlog | TBD | TBD |
| P4 | NS-PE-005 | Backlog/Optional | TBD | TBD |
| Extra | NS-PE-GOLDEN-001 | (not in baseline) | commit dddf8cf | TBD (needs tag+guard) |

---

## 4) Notes / Constraints Learned During Execution (Process Corrections)

- Script-only evidence is mandatory (repo-local .sh + exit code).
- Freeze/merge must follow scripts/release/freeze_task.sh (no manual freeze steps).
- Module Task Map policy is mandatory before starting new module work.
