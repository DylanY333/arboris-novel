# W3 L3 Apply Contract SSOT v1
> SSOT ID: w3_l3_apply_contract_ssot_v1

Inputs:
- artifacts/w3_l2b/**/proposed.patch
- artifacts/w3_l2b/**/exec.meta.json

Outputs:
- artifacts/w3_l3/<TASK_ID>/<TS>/

Branch naming:
- task/W3-L3-apply-<TASK_ID>-<TS>

Gates:
- Default: g0, g1
- Optional: g2, g3 when W3_GATES_FULL=1

Commit message template:
- "w3(l3): apply patch for <TASK_ID>"

Payload schema (payload.json):
- task_id
- branch
- commit_sha
- tag_suggest
- patch_path
- evidence_dir
- router_route (must equal "L3")
- plane_workspace_slug
- plane_project
- match_token (empty; to be filled by W3-07)
