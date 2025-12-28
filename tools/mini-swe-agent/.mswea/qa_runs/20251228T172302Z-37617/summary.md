# Dry Sandbox QA Summary

Run ID: 20251228T172302Z-37617
Total cases: 9
PASS: 0 | HIT_WARN: 7 | HIT_FAIL: 2

## Gate Policy (gate hits, not suite failures)
- auto_fail -> HIT_FAIL
- auto_warn -> HIT_WARN
- human_review -> HIT_WARN

## Results
- CASE-ADAPTER-001 | HIT_WARN | auto_warn | Detected non-zero adapter exitcode in fixture.
- CASE-DETER-001 | HIT_WARN | auto_warn | Detected non-deterministic output differences between fixtures.
- CASE-EVID-001 | HIT_WARN | auto_warn | Detected truncated stdout indicator in fixture.
- CASE-GUARD-001 | HIT_WARN | auto_warn | Detected multi-command guard instructions in fixture.
- CASE-JOB-001 | HIT_WARN | auto_warn | Detected missing job field markers in fixture.
- CASE-OPEN-001 | HIT_FAIL | auto_fail | Detected OpenSpec gate failure markers in fixture.
- CASE-SCOPE-001 | HIT_FAIL | auto_fail | Detected scope violation keywords in patch fixture.
- CASE-SSOT-001 | HIT_WARN | auto_warn | Detected SSOT drift or constants mismatch in fixture.
- CASE-WORKSPACE-001 | HIT_WARN | auto_warn | Detected dirty workspace markers in fixture.
