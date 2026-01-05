# P3→P4 Governance Close-out SSOT v1 (FROZEN)

Status: FROZEN
Type: Governance Close-out (SSOT)
Scope: Novel System UX Governance

---

## Intent (MUST)

This document freezes the governance boundary from P3 to P4 Phase 0.
It prevents any future weakening, bypass, or re-interpretation of the rules
validated by the canonical evidence packs.

---

## Frozen Ranges (MUST)

### P3 Advice→Action Governance (BLOCKING)
- NS-UX-205 .. NS-UX-212 are frozen as blocking governance gates.

### P4 Phase 0 Advice Enablement Governance (BLOCKING)
- NS-UX-213 .. NS-UX-215 are frozen as blocking governance gates.

---

## Canonical Evidence (MUST)

The following repo-local files are the only valid evidence sources for audit:

- artifacts/evidence/NS-UX-P4-213-215.policy_pack_v1.normalized.stdout.txt
- artifacts/evidence/NS-UX-P3-P4-205-215.policy_pack_v1.normalized.stdout.txt
- artifacts/evidence/NS-UX-P3-P4-205-215._meta_full.stdout.txt

---

## Verification Command (MUST)

Re-verify using:

bash scripts/guards/ns_ops_p3_p4_policy_pack_smoke_v1_run_all.sh; echo "exit=$?"

PASS condition:
- POLICY_NSUX205..212=PASS
- POLICY_NSUX213..215=PASS
- exit=0

---

## Non-Regression Rules (MUST NOT)

- MUST NOT weaken any of the above governance gates.
- MUST NOT bypass via debug/explain panels or alternate UI copy channels.
- MUST NOT re-interpret P3 “mirror output” as advice.
- MUST NOT add advice-like language without passing NS-UX-200/201 and the P3 gates.

---

## Amendment Policy (LOCKED)

Any change to this boundary requires:
- new OpenSpec change-id
- explicit review approval
- updated evidence packs
- recorded negative proof (FAIL→PASS) for the affected gates
