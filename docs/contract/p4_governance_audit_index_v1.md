# P4 Governance Audit Index SSOT v1 (READ-ONLY)
Status: FROZEN
Scope: P4 governance chain audit (205–239) + smoke verification

## System Intent (MUST)
This index defines the canonical audit surface for P4 governance.
It MUST be sufficient to verify:
- policies exist
- policies are enforced via meta-guard
- pass/fail is observable and reproducible

## Canonical Evidence Source (MUST)
- scripts/guards/ns_evidence_meta_guard_v1_run_all.sh

## Required PASS Signals (MUST)
A PASS audit run MUST include:
- exit=0
- POLICY_NSUX205=PASS
- POLICY_NSUX216=PASS
- POLICY_NSUX229=PASS
- POLICY_NSUX233=PASS
- POLICY_NSUX234=PASS
- POLICY_NSUX239=PASS

## Required FAIL Signals (MUST)
A FAIL audit run MUST include:
- exit=1 (or non-zero)
- at least one BLOCKED_BY_* flag
- at least one POLICY_NSUX*=FAIL line

## Artifact Policy (MUST)
- artifacts/** are runtime evidence and MAY be gitignored.
- docs/contract/** and docs/closeout/** are canonical governance records and MUST be committed.

## Smoke Guard (MUST)
A repo-local smoke guard MUST exist to run meta-guard and assert Required PASS Signals above.
