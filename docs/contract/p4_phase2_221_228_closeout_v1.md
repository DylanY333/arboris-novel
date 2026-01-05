# P4 Phase 2 Close-out Summary v1 (NS-UX-221–228)

## System Intent
P4 Phase 2 elevates Advice from “language” to “auditable objects”:
- structured units
- no fragmentation or implicit references
- explicit scope binding
- explicit accept/reject event semantics
- application trace, drift check, and audit/liability

## MUST NOT (Anti-pattern)
- Advice embedded inline in explanation/description text
- “previous/that advice” without advice_id
- Global/overall advice without explicit scope binding
- Accept/reject as attitude-only (no event)
- Implicit/automatic application or write-back
- No-audit / no-liability / not-tracked language

## Evidence
- Meta guard full: artifacts/evidence/NS-UX-P4-221-228.meta_guard.stdout.txt
- Policy pack: artifacts/evidence/NS-UX-P4-221-228.policy_pack_v1.stdout.txt
Expected lines:
- POLICY_NSUX221..228=PASS
- exit=0

## Completion
All NS-UX-221–228 are BLOCKING gates and pass under meta guard.
