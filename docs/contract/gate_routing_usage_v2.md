Gate Routing Contract v2 (MANDATORY)

Purpose:
- Eliminate ambiguous rollback.
- Every FAIL must include router output to identify the exact return layer.

MANDATORY on FAIL (Reviewer / PM):
Attach the EXACT stdout (ASCII-only) from:
bash scripts/gates/route_from_review_v2.sh

Required fields (verbatim):
gate=<G0|G1|G2|G3|G4|G5|GX-01..GX-05>
owner=<Architect|Builder|Reviewer|PM|Human(Environment)>
next=<action sentence>
task_type=<SpecDelta|ImplFix|ToolingFix|EnvFix|Governance>

Rules:
- No paraphrase.
- No screenshots.
- No partial lines.
- If missing: submission is NON-REVIEWABLE.
