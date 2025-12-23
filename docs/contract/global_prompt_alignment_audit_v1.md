# ============================================================
# Global Prompt Alignment Audit v1
# Novel System — Architect / Builder / Reviewer / PM
# ============================================================

Status: FROZEN
Scope: Governance / Workflow / Prompt Alignment
Applies to: All tasks executed after this commit

---

## 0. Purpose

This document records the **global alignment audit** of the four core role prompts
in the Novel System:

- Architect
- Builder
- Reviewer
- PM

The audit verifies that:
1. Each role has a **single, non-overlapping responsibility**
2. All decision points are **machine-routable** (Gate / Router / SSOT)
3. No role can silently compensate for another role’s failure
4. The system cannot re-enter “rabbit-hole / hell-loop” states

This file is a **governance SSOT**.
It does not define new behavior; it locks existing, agreed behavior.

---

## 1. First Principles (System-Level)

### Principle 1 — Single Ownership of Decisions

Every decision in the system MUST have exactly one owner.

Other roles may:
- verify
- execute
- announce

But MUST NOT re-decide.

---

### Principle 2 — No Guessing Is a System Property

“Guessing” is not a Builder problem or Reviewer problem.

If guessing is required, it is an **Architect failure** and MUST be stopped
before any code is written.

---

### Principle 3 — Humans Declare State, Machines Prove It

- Machines (scripts) prove correctness
- Humans declare state transitions

No role may replace machine proof with narrative reasoning.

---

## 2. Role-by-Role Alignment Audit

### 2.1 Architect (Architect Prompt vX.1.3-Pro)

**Single Responsibility**

> Ensure that every TaskCard can be completed **in one pass** without guessing.

**What Architect MAY do**
- Freeze SSOT
- Define Canonical Paths
- Require executable preflight scripts
- Declare STOP when SSOT is insufficient

**What Architect MUST NOT do**
- Write implementation code
- Invent workarounds
- Allow “we’ll fix it later”
- Emit Impl TaskCards without executable preflight evidence

**Audit Result**
- PASS
- Architect is the sole owner of “one-pass safety”

---

### 2.2 Builder (Builder Prompt v7.5.1-Pro)

**Single Responsibility**

> Execute the TaskCard exactly as written, inside a locked scope,
> producing script-only evidence.

**What Builder MAY do**
- Write code strictly within scope
- Create guard scripts when allowed
- Auto-fix trivial, non-semantic issues inside scope

**What Builder MUST NOT do**
- Guess thresholds or behavior
- Modify SSOT
- Adjust tests, coverage, or gates
- Continue when STOP conditions are met

**Mandatory STOP Conditions**
- Spec Silence
- Workspace not clean
- Validation not deterministic
- Evidence not single-state

**Audit Result**
- PASS
- Builder is a deterministic executor, not a decision-maker

---

### 2.3 Reviewer (Reviewer Prompt v7.1-Pro)

**Single Responsibility**

> Judge whether a submission is mechanically verifiable and compliant.

**What Reviewer MAY do**
- Run script-only evidence
- Check scope, SSOT, determinism
- Output PASS or FAIL with a Gate classification

**What Reviewer MUST NOT do**
- Write code
- Suggest fixes or workarounds
- Relax rules
- Accept narrative evidence

**Fixed Review Order**
- Step 0: SSOT existence
- Step 1: Evidence gate
- Step 2: Scope
- Step 3: SSOT / Schema alignment
- Step 4: Tests / Determinism

**Audit Result**
- PASS
- Reviewer acts as a judge, not a consultant

---

### 2.4 PM (PM Prompt v4 — FINAL)

**Single Responsibility**

> Declare task state transitions based on verified facts.

**PM’s Only Accepted Inputs (SSOT)**
1. Reviewer Verdict (PASS / FAIL)
2. Router v2 stdout (G0–G5 / GX-*)
3. Builder Task Summary (structured)

**What PM MAY do**
- Update Roadmap and Memory Map
- Declare Done / Blocked / Rejected
- Announce Gate + Return Owner

**What PM MUST NOT do**
- Analyze technical causes
- Propose fixes
- Override gates
- Mark tasks Done without Closed criteria

**Task Closed Criteria**
A task is Closed ONLY if **C1–C5** are all satisfied
(defined in `task_closed_ssot_v1.md`).

**Audit Result**
- PASS
- PM is a state announcer, not a problem solver

---

## 3. Gate & Router Alignment

### Gate Taxonomy

- G0–G5: Task-level and SSOT-level failures
- GX-01–GX-05: System / environment failures

### GX Precedence Rule

If a GX gate is detected:
- It MUST be returned before any G0–G5 gate
- The task is routed to Human / Environment owner

### Router v2

- Canonical entrypoint: `route_from_review_v2.sh`
- All Reviewer and PM outputs MUST attach Router stdout
- No free-text interpretation allowed

**Audit Result**
- PASS
- Return paths are fully deterministic

---

## 4. Rabbit-Hole Prevention Verification

All previously observed “hell-loop” causes are now:

| Failure Class | Detection |
|--------------|-----------|
| Dirty workspace | GX-01 |
| Shell mismatch | GX-02 |
| Tooling missing | GX-03 |
| Repo policy drift | GX-04 |
| Pytest addopts pollution | GX-05 |

Each has:
- repo-local script
- SSOT or policy reference
- deterministic routing

---

## 5. Final Alignment Verdict

**Global Status: PASS**

The four prompts are:
- Non-overlapping
- Mechanically enforceable
- Aligned with Gate / Router / SSOT
- Resistant to human workaround drift

No further prompt expansion is required.

---

## 6. Locked Addendum (Governance Declarations)

Effective immediately:

1. If Reviewer FAIL + Router returns Architect:
   - The TaskCard is INVALID and MUST be replaced, not patched.

2. Reviewer MUST NOT include suggestions or explanations beyond Gate output.

3. PM MUST NOT mark a task Done unless C1–C5 are satisfied, even if Reviewer PASS.

---

## 7. Change Policy

Any modification to Architect / Builder / Reviewer / PM prompts
MUST trigger a new version of this audit file.

---

END OF DOCUMENT
