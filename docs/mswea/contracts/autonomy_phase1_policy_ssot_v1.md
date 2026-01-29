# Phase 1 Autonomy Policy SSOT (v1)

## Intent
- Define the single source of truth (SSOT) for Phase 1 autonomy execution boundaries.
- Limit executable domains to the minimal Wave 1 set and explicitly bar the Novel system.
- Provide deterministic inputs for guard validation; no forward-looking Phase 2+ scope.

## Scope
- Applies only to Phase 1 (P1) automation and guardrails.
- Do not optimize or extend beyond Wave 1.

## Execution domains
- **Allowed (executable):** Factory, MSWEA Core, Infra / Ops.
- **Explicitly blocked:** Novel system.
- **Implicitly blocked:** Any domain not listed in `allowed_domains`.

## Policy payload (authoritative)
```json
{
  "phase": "1",
  "policy_id": "autonomy_phase1_policy_ssot_v1",
  "allowed_domains": [
    "Factory",
    "MSWEA Core",
    "Infra / Ops"
  ],
  "blocked_domains": [
    "Novel system"
  ],
  "enforcement": {
    "fail_on_unknown": true,
    "fail_on_blocked": true,
    "result_tokens": {
      "pass": "RESULT=PASS",
      "fail": "RESULT=FAIL"
    }
  },
  "wave": "1",
  "notes": [
    "Novel system is non-executable in Phase 1.",
    "Requests must declare a domain; unknown domains fail closed.",
    "Guard output must include RESULT=PASS or RESULT=FAIL with reason."
  ]
}
```
