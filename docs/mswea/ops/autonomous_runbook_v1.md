# Autonomous Runbook v1

## Purpose
Define operational boundaries, retries, and handoff behavior for autonomous runs.

## Allowed Behaviors
- Run preflight, execute tasks within scope, and produce runner artifacts.
- Read and write within approved workspace boundaries.
- Stop and handoff on any policy boundary or assumption break.

## Disallowed Behaviors
- Bypass preflight.
- Enact policy changes without human approval.
- Perform actions outside declared scope or permissions.

## Retry and Cooldown
- Max retries: 1 unless a task-specific override is documented.
- Cooldown: 10 minutes between retries.
- Stop conditions: repeated failure of same preflight check or assumption break.

## Notification and Handoff
- Handoff packet MUST include:
  - Status (BLOCKED or ASSUMPTION_BREAK)
  - Blocked taxonomy category
  - Evidence links (stdout artifact path)
  - Required decision

## Escalation
- Escalate to human for any assumption break, scope change, or policy promotion.
