# PM Reviews for Module Maps v2 (append-only, evidence-gated)

Purpose:
- Record PM decisions that adjust task status/ordering/risk for each module map.
- Optional auto-apply can copy approved status overrides into module reconciliation docs.

Files:
- moduleX_pm_review_v1.md (append-only)
- _template_pm_review_v1.md (format)

Workflow (required):
1) Write/append PM review notes:
   docs/module_maps/pm_reviews/moduleX_pm_review_v1.md

2) If you include APPLY lines, run auto-apply on clean main:
   bash scripts/release/pm_apply_suggestions.sh; echo "exit=$?"

3) If auto-apply appended overrides, commit the resulting doc changes immediately:
   git add docs/module_maps/module*_reconciliation_v1.md
   git commit -m "docs(module_maps): apply PM overrides (evidence-gated)"

Hard rules:
 D1) Append-only: never edit old entries.
 D2) Auto-apply is evidence-gated:
     - tag exists on main AND guard exists+executable+exit=0 on main.
 D3) No partial writes:
     - items failing evidence gate are skipped.
 D4) Repo must be clean before running auto-apply.
