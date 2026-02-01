# Failure Taxonomy & STOP Routing SSOT v1

## Failure Codes
- compile_error
- lint_violation
- unit_test_failure
- integration_test_failure
- preapprove_denied
- scope_violation
- unexpected_diff
- empty_output
- codex_cli_error
- unknown_failure

## STOP Routing
- Any failure MUST route to Plane Blocked.
- Blocked.reason = failure_code
- Blocked.note MUST point to evidence path.

## Evidence Contract
Evidence directory MUST allow reverse lookup of:
- gate
- stdout/stderr
- exit_code
- job.json summary
