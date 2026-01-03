# Task Routing Policy SSOT v1

## Purpose
Define the single authoritative policy for routing automation task candidates in the Novel System.

## Rules
### Task Candidate Definition
Task Candidate = Input × Rule × Permission.

### Input Sources (Allowlist Only)
Only the following inputs MAY be routed:
- CI/Guard stdout (machine-generated).
- git diff/patch (textual, replayable).
- artifacts/inbox structured files.
- Explicit FAIL/WARN/BLOCK signals.

All other inputs MUST NOT be routed, including:
- Free-form human text.
- Subjective descriptions.
- Agent-generated ideas.

### Task Types (Frozen Enumeration)
The only allowed task types in v1 are:
- spec_only_delta
- impl_guard_only
- impl_code_only
- test_only
- doc_only

Adding or changing task types MUST require a new governance spec.

### Permission Matrix
| Task Type | Agent Allowed | Allowed Paths | Forbidden Paths |
| --- | --- | --- | --- |
| spec_only_delta | NO | — | openspec/** |
| impl_guard_only | YES | scripts/guards/** | openspec/**, backend/** |
| impl_code_only | YES | backend/** (scoped) | openspec/**, scripts/** |
| test_only | YES | backend/tests/** | openspec/** |
| doc_only | OPTIONAL | docs/** | openspec/** |

spec_only_delta MUST NEVER be executed by an agent.

### Proposal Language Lock (Governance)
All agent outputs MUST use the vocabulary: proposal, candidate, artifact.
Agent outputs MUST NOT use the vocabulary: suggestion, should, better, recommend,
decision, choose, final. Any violation is a Governance FAIL.

### PR / CI Boundary
- Local PASS only produces a candidate.
- PR + CI is the only approval and merge path.
- Agents MUST NOT merge, change labels, or bypass CI.

### Routing Schema (Frozen)
task_candidate:
  input_type: [ci_stdout | git_diff | inbox_artifact]
  detected_signal: [FAIL | WARN | BLOCK]
  task_type: enum
  allowed_paths: list[path]
  forbidden_paths: list[path]
  agent_allowed: boolean
  proposal_only: true

### Validator Requirements (Spec Only)
A validator MUST check:
- task_type is in the frozen enumeration.
- agent_allowed is consistent with allowed_paths/forbidden_paths.
- proposal language lock is not violated.
- forbidden_paths are not targeted.

## Enforcement
- Any routing that violates the input allowlist, task type enum, or permission matrix MUST be rejected.
- Any violation of the proposal language lock MUST fail governance.
- Any attempt to execute spec_only_delta via agent MUST be blocked.

## Examples
### Allowed
- CI stdout with a FAIL signal routes to impl_guard_only targeting scripts/guards/**.
- git diff patch targeting backend/tests/** routes to test_only.

### Forbidden
- Free-text prompt routes to any task type.
- Agent proposes or executes spec_only_delta.
- doc_only routed to openspec/**.
