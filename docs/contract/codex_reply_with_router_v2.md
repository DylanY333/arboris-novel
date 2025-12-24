# Codex/Builder Reviewer Reply Contract v2 (Evidence + Router)

For any non-STOP submission, the reviewer-facing reply MUST be produced by:
- bash scripts/release/evidence_reply_pack.sh <EVIDENCE_SCRIPT> "<TASK_ID>" "<TASK_TITLE>"; echo "exit=$?"

If a task FAILs review, attach Router v2 stdout as a separate fenced block:
- bash scripts/gates/route_from_review_v2.sh < reviewer_fail.txt; echo "exit=$?"
