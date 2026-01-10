# Agent Execution Boundary SSOT v1

Purpose:
- Define the strict boundary between Agent output and execution.

Agent Allowed Actions:
- Produce descriptors, proposals, and packets.
- Provide intent summaries and metadata.

Agent Forbidden Actions (MUST NOT):
- Execute shell, git, or filesystem commands.
- Emit inline commands intended for execution.
- Trigger execution engines directly or indirectly.

Execution Ownership:
- Execution is owned by Factory/Local Exec only.
- Human role is approve/reject/defer.

Violation Handling:
- Any violation MUST be BLOCKED.
- Evidence MUST be recorded.
- No automatic repair is permitted.
