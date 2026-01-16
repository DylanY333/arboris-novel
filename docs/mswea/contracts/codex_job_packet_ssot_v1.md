# Codex Job Packet SSOT v1 (LOCKED)

Status: FROZEN
Applies to: MSWEA Factory Codex job packets and receipts
Effective: immediately

---

## I. Scope

This SSOT defines the canonical Codex Job Packet v1 schema, on-disk layout, and
status semantics. It is the single source of truth for job packet materialization
and mechanical validation. Runtime behavior is out of scope.

---

## II. Canonical Paths (Factory Root)

All paths are relative to FACTORY_ROOT unless otherwise stated.

| Artifact | Canonical Path | Level |
| --- | --- | --- |
| Job packet | decision_inbox/codex_jobs/<job_id>.json | MUST |
| Job done marker | decision_inbox/codex_jobs_done/<job_id>.json | SHOULD |
| Receipt | decision_outbox/receipts/<task_id>.receipt.json | SHOULD |
| Logs | artifacts/logs/codex_jobs/<job_id>.log | MAY |
| Artifacts root | artifacts/codex_jobs/<job_id>/ | MAY |
| Dead-letter | decision_outbox/dead_letter/codex_jobs/<job_id>.json | MUST when status=DEAD |

Rules:
- Paths MUST be deterministic and derived only from FACTORY_ROOT + job_id/task_id.
- Receipt and dead-letter paths are mutually exclusive for a single terminal event.
- Any additional files MUST live under the Artifacts root.

## II.A. Canonical Research Evidence Path (Factory-098)

This repository MUST track the FACTORY-098 GitHub research evidence at:
- docs/mswea/research/FACTORY-098.github_search.md

---

## III. Job Packet Schema (v1)

Schema Version (type): string
- schema_version MUST equal "codex_job_packet_v1".

Required Fields (MUST):
- schema_version: string
- job_id: string
- task_id: string
- request_id: string
- status: enum
- input: object

Optional Fields (MAY/SHOULD):
- created_at: string (RFC3339 UTC, e.g. 2025-01-15T12:30:00Z)
- receipt_path: string (SHOULD be set for DONE/FAIL/DEAD)
- artifacts: object (MAY)

### status enum (frozen)
- PENDING
- RUNNING
- DONE
- FAIL
- RETRY
- DEAD

### status transitions (frozen)
- PENDING -> RUNNING
- RUNNING -> DONE | FAIL | RETRY | DEAD
- RETRY -> RUNNING | DEAD

### request_id
- request_id MUST be a stable correlation id for the originating Factory request.
- If no distinct request id exists, request_id MUST equal task_id.

### input (minimum fields)
input is an object and MUST include:
- mode: string (e.g. TASKCARD_EXEC_IMPL or TASKCARD_EXEC_GOV_SSOT)
- scope_lock: array of strings (paths)
- required_outputs: array of strings

input MAY include additional fields, but they MUST be namespaced under input.*

### receipt_path / artifacts
- receipt_path MUST be an absolute or FACTORY_ROOT-relative path following Canonical Paths.
- artifacts.root (if present) MUST match artifacts/codex_jobs/<job_id>/.
- artifacts.logs (if present) MUST match artifacts/logs/codex_jobs/<job_id>.log.

---

## IV. Reference Mapping (实战对照)

| SSOT Field/Rule | Reference (Repo + Path) | Evidence Note | Level |
| --- | --- | --- | --- |
| status enum + terminal states | taskcluster/taskcluster — services/queue/schemas/v1/task-status.yml | Explicit state enum and terminal outcomes for task status | MUST |
| job packet vs. receipt split | taskcluster/taskcluster — services/queue/schemas/v1/task.yml + task-completed-message.yml | Separate task definition and completion message payload | SHOULD |
| job_id / task_id separation | hashicorp/nomad — api/allocations.go | Allocation includes ID, JobID, TaskStates, ClientStatus | MUST |
| created_at timestamp format | hashicorp/nomad — api/allocations.go | CreateTime/ModifyTime for lifecycle tracking | SHOULD |
| dead-letter isolation | apache/pulsar — pulsar-client-api/.../DeadLetterPolicy.java | Distinct deadLetterTopic from normal flow | MUST |
| artifacts root separation | taskcluster/taskcluster — services/queue/schemas/v1/task.yml | Task definition is separate from artifacts + status | MAY |

---

## V. Versioning

- SSOT ID: codex_job_packet_ssot_v1
- Breaking change: Yes (introduces canonical job packet schema + paths)
- Next change allowed: v2 only
