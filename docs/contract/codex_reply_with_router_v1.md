# Codex Reviewer Reply Contract v1 (Evidence + Router, ASCII-only)

This contract applies to any Codex-produced submission intended for Reviewer.

## GX Precedence (Hard Rule)
- Router MUST run GX detection first.
- If GX triggers, it overrides G0–G5 routing.
- Canonical router entrypoint is scripts/gates/route_from_review_v2.sh.

## Allowed content (ONLY)
1) Evidence stdout produced by ONE repo-local guard script:
- Run:
  bash <guard_script>; echo "exit=$?"
- Paste stdout verbatim (no edits).

2) Router output (verbatim) for the same FAIL/PASS context:
- Run:
  cat review.txt | bash scripts/gates/route_from_review_v2.sh
- Paste the 4 lines verbatim:
  gate=...
  owner=...
  next=...
  task_type=...

## Forbidden content
- No workaround suggestions.
- No paraphrases of stdout.
- No inline command packs / heredoc in chat evidence.

## If guard exits non-zero
- Codex MUST NOT attempt to "fix outside scope".
- Codex MUST include router output so the system routes to the correct owner.
