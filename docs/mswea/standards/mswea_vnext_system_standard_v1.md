# MSWEA vNext System Standard v1

## 1. System Intent
MSWEA vNext is a runner-centric execution and evidence system that controls risk through preflight, blocked taxonomy, and assumption handling, controls entropy through guard manifest and templates, and enables human-approved evolution through evidence mining and policy promotion.

## 2. Roles and Boundaries
- Human: sole authority for assumption breaks, scope changes, and policy promotion decisions.
- Codex/Assistant: prepares plans, executes bounded tasks, and produces evidence, but MUST stop on assumption breaks.
- MSWEA: governance and standards layer defining contracts, taxonomies, and runbooks.
- Runner: the only authorized evidence executor (CLI name: `mswea-runner`).

## 3. Evidence Supremacy
- Runner artifacts (full stdout + exit code + metadata) are the only authoritative evidence.
- Terminal output is never sufficient for evidence.
- Local/manual runs are self-checks only; delivery MUST reference runner artifacts.

## 4. Preflight Gate
- Every run MUST execute preflight before any task execution.
- Preflight failure MUST result in BLOCKED and handoff.
- Preflight MUST validate required tooling and project constraints.

## 5. State Machine
Outcomes are limited to: PASS, FAIL, BLOCKED, ABORT, ASSUMPTION_BREAK.
- PASS: all required checks succeeded.
- FAIL: execution completed but requirements not met.
- BLOCKED: execution did not proceed due to preflight or policy constraint.
- ABORT: execution stopped due to explicit stop condition (not a failure).
- ASSUMPTION_BREAK: a declared assumption failed, requiring human decision.

## 6. Guard Standards
- Guards MUST be one-shot and produce deterministic stdout artifacts.
- Guards MUST include key output lines for machine parsing.
- Guard naming MUST follow the guard naming and directory standard.

## 7. Policy Pack
- Every run MUST generate a policy pack containing evidence links, FAIL summaries, and trend notes.
- Policy packs MUST conform to the policy pack schema.
- Policy promotion is proposal-only and MUST require human approval.

## 8. Autonomous Mode
Autonomous mode MAY perform bounded tasks that do not cross scope, permission, or policy boundaries.
- Disallowed actions MUST cause immediate stop and handoff.
- Max retries, cooldown, and stop conditions are defined in the autonomous runbook.

## 9. Evolution Mode
- Evidence mining MAY propose policy updates.
- Promotion flow is: proposal -> human approval -> enact.
- Automatic enactment is prohibited.

## 10. Definition of Done (DoD)
- PASS: runner artifact present, checks met, policy pack generated.
- FAIL: runner artifact present, failure recorded, policy pack generated.
- BLOCKED: preflight/constraint block recorded with taxonomy and handoff.
- ABORT: stop reason recorded and handoff generated.
- ASSUMPTION_BREAK: assumption recorded, handoff generated, execution halted.
