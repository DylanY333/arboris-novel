# Gate Routing Contract v1 (SSOT, ASCII-only)

Goal:
- Make "return to which layer" mechanical.
- Prevent rabbit-hole loops caused by wrong escalation.

## GX Precedence (Hard Rule)
- Router MUST run GX detection first.
- If GX triggers, it overrides G0–G5 routing.
- Canonical router entrypoint is scripts/gates/route_from_review_v2.sh.

## Canonical Router Command (single source)
- Input: full reviewer verdict text OR full guard stdout
- Output: 4 lines (gate/owner/next/task_type)

```bash
cat review.txt | bash scripts/gates/route_from_review_v2.sh
# or
bash scripts/gates/route_from_review_v2.sh review.txt
```

## Reviewer Rule (MANDATORY on FAIL)
If Verdict is FAIL (any reason):
- Reviewer MUST include the router output in the review message verbatim.
- No workaround text beyond "next=" line is allowed.

## PM Rule (MANDATORY on FAIL)
When PM receives a FAIL:
- PM MUST forward the router output verbatim to Architect (and Builder if owner indicates).
- PM MUST NOT invent workaround steps.
- PM may add scheduling/priority notes only.

## UNCLASSIFIED behavior (safety)
If router output shows:
- gate=UNCLASSIFIED
Then the task must be treated as a system-level ambiguity:
- Owner: Human+Architect
- Next: collect missing evidence (full stdout / full verdict / exact failing command)
