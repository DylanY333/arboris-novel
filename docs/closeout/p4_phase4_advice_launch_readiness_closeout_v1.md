# P4 Phase 4 Close-out SSOT v1 — Advice Launch Readiness

Status: FROZEN  
Scope: P4 Phase 4 (P4-001..P4-010) — unify author-visible exits under deterministic gates

## System Intent (MUST)
Phase 4 ensures all author-visible outputs (WritingDesk / Chat / Explain / Voice) are:
1) wrapped in a canonical envelope SSOT
2) checked by a single backend author-visible gate (mechanical invariants)
3) enforced via meta-guard wiring **BLOCKING** (missing/failed wiring blocks)

## Canonical SSOT (MUST)
- Envelope: docs/contract/p4_advice_output_envelope_ssot_v1.md
- Audit Index: docs/contract/p4_governance_audit_index_v1.md

## Canonical Commands (MUST)
### Meta guard (blocking)
bash scripts/guards/ns_evidence_meta_guard_v1_run_all.sh; echo "exit=$?"

## Required PASS Signals (MUST) — Phase 4 Wiring BLOCKING
A valid Phase 4 PASS run MUST include:
- === P4 Phase 4 Wiring (BLOCKING) ===
- POLICY_P4_WIRING_GATE=PASS
- POLICY_P4_WIRING_WRITINGDESK=PASS
- POLICY_P4_WIRING_CHAT=PASS
- POLICY_P4_WIRING_EXPLAIN=PASS
- POLICY_P4_WIRING_VOICE=PASS
- exit=0

## Required FAIL Signals (MUST)
Any FAIL/MISSING in wiring MUST:
- print POLICY_P4_WIRING_*=FAIL or =MISSING
- print BLOCKED_BY_P4_WIRING_*=1
- exit=1

## Evidence Notes
- artifacts/** may be gitignored; they are not required for close-out.

## Phase 4 Commit Evidence (manual list)
- P4-009: ops(guards): make p4 phase4 wiring blocking v1
- Fix: b737390 fix(p4): make writingdesk snapshot api tests httpx-compatible v1
