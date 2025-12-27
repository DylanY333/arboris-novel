# Guard Template Requirements v1 (SSOT, READ-ONLY)

## Required Sections (MUST)
Every new guard script MUST include, at minimum, the following sections:
- workspace status
- scope guard
- dependency checks
- python compile (py_compile)
- pytest (targeted)
- exit=0 on PASS

## Policy References (MUST)
Every new guard script MUST explicitly state compliance with:
- `docs/contract/tag_head_policy_v1.md`
- `docs/contract/guard_cache_ignore_policy_v1.md`

## Prohibitions
- Guard scripts MUST NOT introduce ad-hoc tag or ignore rules that conflict with the SSOTs above.
