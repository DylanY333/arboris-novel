# Gate Routing Usage v2 (Router Supremacy, Script-only)

Rules:
- Reviewer FAIL MUST include Router v2 stdout (4 lines):
  gate=...
  owner=...
  next=...
  task_type=...

Canonical router entrypoint:
- bash scripts/gates/route_from_review_v2.sh < review.txt

Router never fails (exit=0). It only routes.

Builder/Reviewer/PM MUST NOT invent return paths outside router.
