# 🧱 External Memory Reconciliation — Module 5 (Evaluator) v1

This document reconciles:
1) Authoritative baseline (user backup) — SOURCE OF TRUTH for intended plan
2) Repo-verified reality (tags/guards/commits) — append-only evidence snapshots
3) PM corrections — only applied when backed by repo evidence (tag+guard) or an explicit PM decision record

Rules:
- Baseline section is preserved as-is (do not rewrite it).
- Evidence snapshots are append-only (never edit old snapshots).
- If a baseline status conflicts with repo evidence:
  - Repo wins ONLY when there is tag + guard entrypoint on main.
  - Otherwise keep baseline as historical and mark Final as TBD/partial.

---

## 1) Authoritative Baseline (User Backup)

Source: User-provided Module 5 backup. Semantics preserved.

### E1 — Scene Metrics
- NS-EVAL-001 — Scene Evaluator Spec v1 (Done)
- NS-EVAL-001-Impl — Scene Evaluator v1 Implementation (Done)

### E2 — Template / Pattern Fit
- NS-EVAL-002 — Pattern Fit Scorer Spec (Done)
- NS-EVAL-002-Impl — Pattern Fit Scorer Implementation (Backlog)

### E3 — Pipeline Health (RAG Setting Evaluator)
- NS-EVAL-003 — RAG Setting Evaluator Spec v1 (Done)
- NS-EVAL-003-Impl — RAG Setting Evaluator Implementation (Backlog)

### E4 — Quality Predictor
- NS-EVAL-004 — Scene Quality Predictor Spec (Done)
- NS-EVAL-004-Impl — Scene Quality Predictor Implementation (Backlog)

### E5 — Revision Advisor
- NS-EVAL-005 — Revision Advisor Spec v1 (Done)
- NS-EVAL-005-Impl — Revision Advisor Implementation (Backlog)

### EX — Evaluation Pipeline / Market
- NS-EVAL-010 / 011 / 012 (Backlog / Future)

---

## 2) Repo-Verified Reality (Append-only Evidence Snapshots)

Status: PARTIALLY RECONCILED (until tag+guard evidence exists on main)

Do not edit snapshot blocks below once appended.

---

## 3) PM Corrections (Only if backed by evidence)

Rules:
- Record PM corrections as bullet points with:
  - What changed
  - Why (PM decision)
  - Evidence requirement (tag+guard OR explicit PM decision record)
- If no evidence yet: keep as "pending".

