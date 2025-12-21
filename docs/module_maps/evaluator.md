# Module 5 — Evaluator Layer
## Canonical Task Map v1 (SSOT)

This document is the canonical planning SSOT for Module 5 (Evaluator Layer).
Any Architect TaskCard related to Evaluator MUST conform to this map.
Skipping any required item is a process violation.

---

## Scope

This map governs ALL evaluator-type modules under Module 5, including:
- Scene Evaluator (E1)
- Pattern Fit Scorer (E2)
- RAG Setting Evaluator (E3)
- Scene Quality Predictor (E4)
- Revision Advisor (E5)

---

## Core Principle

No Evaluator Implementation Task may be created unless all mandatory SSOT
tasks for that evaluator are DONE.

Implementation-first is forbidden.

---

## Canonical Evaluator Task Structure

For each evaluator module, the following task sequence is mandatory and ordered.

---

### 0. Module Declaration (One-time)

Purpose:
- Define evaluator role
- Define consumers and producers
- Deterministic / offline guarantee

File:
- openspec/specs/eval/<module>_spec.md

---

### 1. Inputs SSOT (MANDATORY)

Purpose:
- Freeze input surfaces

File:
- openspec/specs/eval/<module>_inputs_v1.md

Rules:
- Naming-only
- No behavior
- No computation

---

### 2. Outputs SSOT (MANDATORY)

Purpose:
- Freeze output keys

File:
- openspec/specs/eval/<module>_outputs_v1.md

Rules:
- Naming-only
- No schema inference

---

### 3. Weights / Constants SSOT (CONDITIONAL)

Required if numeric values exist.

File:
- openspec/specs/eval/<module>_weights_v1.md
  or
- openspec/specs/eval/<module>_constants_v1.md

Rules:
- key: number only
- rg-hittable
- Values are contract

---

### 4. Rules SSOT (CONDITIONAL)

Required if interpretation exists.

File:
- openspec/specs/eval/<module>_rules_v1.md

Rules:
- Naming + text only
- No thresholds
- No computation

---

### 5. Canonical Paths Freeze (MANDATORY)

Purpose:
- Prevent path drift

Artifacts:
- Runtime file placeholder
- Test file placeholder
- Constants SSOT placeholder

Script:
- scripts/guards/<task>_canonical_paths_v1_run_all.sh

---

### 6. Implementation Task (LAST)

Allowed only if steps 0–5 are DONE.

Rules:
- Consume-only
- Deterministic
- No schema changes
- No new SSOT

---

## Hard Enforcement Rules

- Missing Inputs SSOT → STOP
- Missing Outputs SSOT → STOP
- Numeric logic without constants SSOT → STOP
- Interpretive behavior without rules SSOT → STOP
- Impl before canonical paths → STOP

---

## Architect Mandatory Usage

Before emitting any Evaluator TaskCard, Architect MUST answer:

"Which step (0–6) of the Canonical Task Map is this task?"

If unclear, TaskCard MUST NOT be created.

---

## Example — Revision Advisor (E5)

0. NS-EVAL-005 Spec  
1. NS-EVAL-005-Delta-Inputs  
2. NS-EVAL-005-Delta-Outputs  
3. NS-EVAL-005-Delta-Thresholds  
4. NS-EVAL-005-Delta-Rules  
5. NS-EVAL-005-Delta-CanonicalPaths  
6. NS-EVAL-005-Impl  

Sequence is canonical and non-reorderable.

---

Architect responsibility:
Not to fix missing pieces later,
but to ensure no missing pieces exist.
