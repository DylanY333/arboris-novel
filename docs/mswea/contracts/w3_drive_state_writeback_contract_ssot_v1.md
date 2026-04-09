# W3 Drive State Writeback Contract SSOT v1
> SSOT ID: w3_drive_state_writeback_contract_ssot_v1

Purpose:
- MAC_A generates a writeback plan (outbox) for Plane state updates.
- MAC_B performs the actual writeback using tokens.

Inputs (priority order):
1) artifacts/w3_queue/spec_only/*.json
2) artifacts/w3_l2b/**/meta.json
3) docs/mswea/contracts/w3_router_policy_ssot_v1.md

Output path:
- artifacts/w3_drive/outbox/<UTC_TS>/writebacks.json

writebacks.json schema (array of objects):
- task_id (string, required)
- plane_wid (string, optional; may be empty)
- target_state_name (string, required)
- route (string, required)
- comment (string, required; short)
- evidence (object, optional; may include worktree/prompt/evidence_dir)

Router binding:
- Must follow docs/mswea/contracts/w3_router_policy_ssot_v1.md.
- Spec Ready -> Ready for L2B.

Fail-closed:
- Invalid router SSOT -> FAIL.
- Invalid writebacks.json schema -> FAIL.

Security:
- No token or secret values are allowed in the outbox payload.
