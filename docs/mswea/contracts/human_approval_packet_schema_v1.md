# Human Approval Packet Schema v1

Required fields:
- schema_version
- approval_id
- task_id
- descriptor_id
- risk_level
- summary
- status (APPROVED|REJECTED|DEFERRED)
- reason

Rules:
- Humans may only set status to APPROVED, REJECTED, or DEFERRED.
- Reason is optional but tracked.
- Packets MUST NOT contain executable commands.
