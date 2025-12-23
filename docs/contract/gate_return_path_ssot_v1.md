Gate Return Path SSOT v1

SSOT:
- The ONLY authoritative return-path decision is the router output produced by:
  bash scripts/gates/route_from_review_v2.sh

Interpretation rules:
- If router outputs gate=GX-* : treat as system/environment/tooling/policy issue; follow owner+next.
- Else gate=G0..G5 : treat as normal delivery gates; follow owner+next.
- Humans MUST NOT override router outcome in prose.

Required output fields (verbatim):
gate=<G0|G1|G2|G3|G4|G5|GX-01..GX-05>
owner=<Architect|Builder|Reviewer|PM|Human(Environment)>
next=<action sentence>
task_type=<SpecDelta|ImplFix|ToolingFix|EnvFix|Governance>

Contract:
- Reviewer FAIL and PM intake MUST include the router block exactly.
- Codex/Builder reply MUST include router block exactly.
