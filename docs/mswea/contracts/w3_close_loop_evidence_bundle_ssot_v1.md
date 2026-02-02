# W3 Close-loop Evidence Bundle SSOT v1
> SSOT ID: w3_close_loop_evidence_bundle_ssot_v1

Close-loop payload (MAC_A generated, MAC_B writes back) MUST contain:

- task_id
- patch_path (relative or absolute)
- patch_sha256
- l3_branch
- l3_commit (optional for dryrun)
- l2b_worktree
- prompt_file
- evidence_dir
- mode (dryrun/live)

Rules:
- Payload must not include any token or secret values.
- Payload must be JSON and stored under artifacts/w3_payloads/<TASK_ID>/<TS>/payload.json.
