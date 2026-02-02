# W3 Pipeline Template SSOT v1
> SSOT ID: w3_pipeline_template_ssot_v1

This SSOT freezes the W3 pipeline template proven on W2-11:

1) L2B (interactive codex in worktree, patch-only)
2) Export patch from worktree
3) L3 apply window (apply check -> apply -> gates -> commit)
4) L3.5 tag (freeze apply result)
5) L4 close-loop writeback (MAC_B token only)

Mandatory invariants:
- Main repo remains clean throughout L2B.
- No manual edits on the main repo during L2B; only worktree changes.
- Patch export uses git add -N for untracked new files.
- L3 apply occurs on a new branch; no direct merge to main.
- L4 writeback happens on MAC_B only and must not embed tokens in payloads.

Deterministic markers:
- L2B_WORKTREE
- PROMPT_FILE
- PATCH_PATH
- L3_BRANCH
- PAYLOAD_PATH
- RESULT=PASS
