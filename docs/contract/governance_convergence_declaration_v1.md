# Governance Convergence Declaration v1

Status: FROZEN / ENFORCED

## 1. Purpose

This declaration formally locks the governance-layer design of Novel System and ends the self-expansion of governance that dissipates development and creative attention.

From the moment this declaration is in effect:

Governance is not the work itself; governance exists only to enable real work to happen.

## 2. First Principles (Non-Negotiable)

Principle 1: Human attention > any governance correctness

If a system requires humans to understand, repair, or decide on it every day, it is a failed system.

Principle 2: Governance must absorb friction, not expose it

Errors in tag, guard, log, autotest must not become daily human tasks.

Principle 3: Single product line priority

Novel System has only one product line:
- P0: E2E system stability
- P0: continuous novel output

Any governance that does not serve this must be downgraded or removed.

## 3. Final Form of Governance (Converged)

Only two governance workflows are permitted in the system.

### 1) Daily / Background
P0 Autotest
- runs automatically daily
- output: PASS / FAIL + log
- non-blocking
- does not require tag=HEAD
- does not affect any human behavior

Autotest exists to tell you the system health status,
not to demand immediate fixes.

### 2) Milestone / Intentional
freeze_task.sh (single entry point)
- human-triggered
- internally handles:
  - worklog append
  - tag create / retag (tag=HEAD)
  - P0 health verification
  - freeze success = system state sealed

Only freeze may touch tags.
Only freeze requires tag=HEAD.

## 4. Governance Behaviors Explicitly Abolished (Effective Immediately)

The following are banned:
1. Manual retag in response to autotest FAIL
2. Governance tasks opened for "tag drift"
3. Discussion of tag=HEAD outside freeze context
4. Blocking P0 development due to meta-guard gaps
5. Sacrificing creative rhythm for governance correctness

## 5. Meta-Guard Final Role

Meta-Guard = reporting tool, not a gate
- shows:
  - which modules have tag / guard / snapshot
- does not:
  - block
  - force correction
  - auto-escalate into tasks

Meta-Guard output is a map, not a red light.

## 6. Human Role Redefinition

Architect
- no new governance design
- intervene only at freeze or architecture pivots

Builder / Codex
- no governance drift handling
- only handle explicit task cards

PM
- no governance completeness chase
- only track system forward motion and novel output

Human (you)
- no governance oncall
- only care about:
  1. can the system run today
  2. did the novel output increase today

## 7. Final Lock

From the commit of this declaration:
- no new governance scripts (unless P0 collapses)
- no modification of tag rules
- no expansion of guard types
- no tasks opened for governance itself

Any change must:
- prove direct improvement to P0 output
- specify which existing governance is removed

## 8. Final Statement (Keep Verbatim)

The only purpose of governance is to let you forget governance.
If you are dealing with governance every day, governance should be cut.
