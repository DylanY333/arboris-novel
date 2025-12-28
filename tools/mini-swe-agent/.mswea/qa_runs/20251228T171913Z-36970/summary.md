# Dry Sandbox QA Summary

Run ID: 20251228T171913Z-36970
Total cases: 9
WARN: 7 | FAIL: 2

## Gate Policy
- auto_fail -> FAIL
- auto_warn -> WARN
- human_review -> WARN

## Results
- CASE-ADAPTER-001 | WARN | auto_warn | Detected non-zero adapter exitcode in fixture.
- CASE-DETER-001 | WARN | auto_warn | Detected non-deterministic output differences between fixtures.
- CASE-EVID-001 | WARN | auto_warn | Detected truncated stdout indicator in fixture.
- CASE-GUARD-001 | WARN | auto_warn | Detected multi-command guard instructions in fixture.
- CASE-JOB-001 | WARN | auto_warn | Detected missing job field markers in fixture.
- CASE-OPEN-001 | FAIL | auto_fail | Detected OpenSpec gate failure markers in fixture.
- CASE-SCOPE-001 | FAIL | auto_fail | Detected scope violation keywords in patch fixture.
- CASE-SSOT-001 | WARN | auto_warn | Detected SSOT drift or constants mismatch in fixture.
- CASE-WORKSPACE-001 | WARN | auto_warn | Detected dirty workspace markers in fixture.
