# Auto Failure / Lock / Triage Rules SSOT v1

## Purpose
Freeze the single authoritative failure classification and handoff rules for automation,
covering git index.lock, permission/sandbox failures, repo root mismatches, and concurrent git usage.

## Rules
### Rule 1 - Agent No-Commit
mini SWE agent MUST NOT:
- run git commit
- run git push
- run git merge
- modify .git/**

Commit authority is reserved for:
- a human operator, or
- CI / a dedicated single-writer runner.

### Rule 2 - Proposal-Only Output
When a candidate is ready, automation MUST output a proposal/candidate artifact.
Automation MUST NOT imply a completed commit or merge.

### Failure Classification (Frozen Enum)
All automation failures MUST be classified as one of:
- REPO_LOCK_OR_PERMISSION
- WORKSPACE_DIR_MISMATCH
- CONCURRENT_GIT_PROCESS

#### REPO_LOCK_OR_PERMISSION
Any of the following MUST classify as REPO_LOCK_OR_PERMISSION:
- Unable to create .git/index.lock
- git reports Operation not permitted or Permission denied for .git/** writes
- Any write failure under .git/**

#### WORKSPACE_DIR_MISMATCH
Any of the following MUST classify as WORKSPACE_DIR_MISMATCH:
- Working directory differs from git rev-parse --show-toplevel
- lock deletion/check occurs outside repo root

#### CONCURRENT_GIT_PROCESS
Any of the following MUST classify as CONCURRENT_GIT_PROCESS:
- lsof or system checks show an IDE/agent/git process holding .git/**

### Mandatory Artifacts on Failure
On any failure classification, automation MUST output these artifacts and MUST NOT retry commit:

commit_intent.json (frozen schema):
{
  "type": "commit_intent",
  "summary": "docs: add task routing policy SSOT v1",
  "files": [
    "task_routing_policy_ssot_v1.md",
    "README.md"
  ],
  "guard_status": "PASS",
  "repo_root": "/absolute/path/to/repo",
  "failure_class": "REPO_LOCK_OR_PERMISSION"
}

triage_report.txt MUST include:
- current working directory
- git rev-parse --show-toplevel output
- the failing git command and stderr
- timestamp

### Hand-off Policy
After emitting failure artifacts:
- automation MUST stop
- automation MUST NOT retry commit/push
- hand-off MUST be to a human or CI runner

## Enforcement
The following are Governance FAIL:
- agent runs git commit
- agent creates/removes .git/index.lock
- automation retries commit after failure classification
- automation uses decision language such as "committed" or "merged"

## Examples
Allowed:
- "Generated commit intent. Commit blocked due to REPO_LOCK_OR_PERMISSION. Hand-off required."

Forbidden:
- "I committed the changes after fixing index.lock."
