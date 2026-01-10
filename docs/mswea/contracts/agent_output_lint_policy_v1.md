# Agent Output Lint Policy v1

Purpose:
- Block any Agent output that contains execution intent or commands.

Forbidden patterns:
- git merge / checkout / push / reset / rebase / commit
- rm / mv / chmod / chown / sudo
- shell pipes, redirects, or subshells

Placement:
- Lint runs before descriptor creation and before inbox enqueue.

Outcome:
- Any match MUST fail with evidence.
