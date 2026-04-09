# W3 Loop Daemon Policy SSOT v1
> SSOT ID: w3_loop_daemon_policy_ssot_v1

Policy:
- Default MODE=auto.
- In MODE=auto, W3-05 is skipped (no codex execution).
- In MODE=drain, W3-05 may run only when CONFIRM_EXECUTION=yes; otherwise skip with SKIP_REASON=needs_human_confirm.
- No Plane writebacks on MAC_A; no token usage.
- Empty queues must still return PASS.
- If KillSwitch=ON: only W3-03 (pull) and W3-04 (generate) are allowed; subsequent stages must be skipped.
