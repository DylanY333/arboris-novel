# P0 Autotest Auto-Retag Policy v1 (SSOT)

Status: ACTIVE
Owner: Governance
Scope: System Construction Phase
Type: Governance SSOT (Spec-only)

---

## Trigger Condition

When ns_p0_autotest_v1_run_all.sh exits with exit=0

---

## Mandatory Action

scripts/release/retag_p0_head_v1.sh MUST be executed

---

## Scope

This rule applies ONLY to P0 tags

---

## Failure Safety

If any P0 gate fails, auto-retag MUST NOT run

---

## Governance Intent

The purpose is to eliminate manual tag drift during daily runs
