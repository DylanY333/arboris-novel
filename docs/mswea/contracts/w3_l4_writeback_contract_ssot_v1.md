# W3 L4 Writeback Contract SSOT v1
> SSOT ID: w3_l4_writeback_contract_ssot_v1

Inputs:
- artifacts/w3_l3/**/payload.json

Outputs:
- artifacts/w3_l4/<TASK_ID>/<TS>/
  - writeback.stdout.txt
  - writeback.stderr.txt
  - writeback.exitcode.txt
  - result.txt

Remote execution:
- SSH to MAC_B (host/user/port from plane_pipeline_endpoints_ssot_v1.md)
- Run: ~/mswea_runner_surface/close_loop/runbooks/w3_mac_b_writeback_runbook_v1.sh
- Provide payload.json via stdin

Required payload fields:
- task_id
- branch
- commit_sha
- patch_path
- evidence_dir
- router_route
- plane_workspace_slug
- plane_project
- match_token

Route acceptance:
- router_route must be "L3" or "L4"

Expected writeback markers:
- WRITEBACK_OK=true
- IDEMPOTENCY_RESULT=PASS
- DRIFT_FOUND=0
