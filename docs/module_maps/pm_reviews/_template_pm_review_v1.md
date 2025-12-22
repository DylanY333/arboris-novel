# PM Review Notes (Template) v2 (append-only)

Rules:
- Append-only: never edit old entries; add new entries at bottom.
- ASCII-only: no curly quotes, no long dashes.

## Entry

- Timestamp (UTC): YYYY-MM-DDTHH:MM:SSZ
- Module: module1|module2|module3|module4|module5|module6|module7|module8|module9|module10|module11|module12
- TaskID(s): CSV (e.g., NS-EVAL-004-Impl-v1,NS-EVAL-004-Delta-IO-v1)
- Correction Type: Status|Scope|Ordering|Naming|Evidence|Risk
- PM Decision: (short, deterministic)
- Proposed Change: (what should change in module map)

## Machine-parseable APPLY lines (optional)

Format (one per task):
- APPLY: <TaskID> -> <FinalStatus> | tag=<TAG_ON_MAIN> | guard=<REPO_RELATIVE_GUARD_PATH>

Allowed FinalStatus:
Done|Doing|Ready|Backlog|Future|Blocked|TBD

Hard requirements for auto-apply:
- tag MUST exist on main:
  git rev-parse -q --verify "refs/tags/<TAG>^{}"
- guard MUST be repo-relative (no leading slash, no ~, no ..)
- guard MUST exist on main, be executable, and exit 0:
  bash <guard>; echo "exit=$?"

Notes:
- Auto-apply appends an "Applied PM Overrides (auto)" block to the module reconciliation doc.
- Auto-apply never rewrites baseline or old evidence snapshots.
