## 1. Implementation
- [x] 1.1 Add `scripts/release/retag_p0_head_v1.sh` (script-only, ASCII-only)
- [x] 1.2 Append-only worklog update in the retag script (no edits to prior lines)
- [x] 1.3 Retag configured P0 tags to HEAD and verify tag=HEAD
- [x] 1.4 Update release docs to reference the retag entrypoint (P0 tag=HEAD SSOT)

## 2. Verification
- [x] 2.1 Run `scripts/release/retag_p0_head_v1.sh` on a clean repo
- [x] 2.2 Run `scripts/guards/ns_p0_autotest_v1_run_all.sh` and confirm exit=0
