# Module 4 — StoryEngine
# Canonical Paths v1 (SSOT)

Status: ACTIVE
Owner: Architect
Enforcement: MANDATORY

This document freezes the ONLY legal canonical paths for StoryEngine.
All future StoryEngine / Workflow tasks MUST comply with this SSOT.

## Canonical Inputs (READ-ONLY)
The following inputs are the only permitted read sources:
- payload_v3.orchestrator_context
- payload_v3.template_context
- payload_v3.worldbook_context
- payload_v3.character_context

StoryEngine MUST treat all inputs as read-only.

## Canonical Processing Order (FIXED)
The execution order is fixed and MUST NOT be reordered:
1. assemble_story_context
2. apply_story_workflow
3. render_story_output

No additional steps or branches are permitted.

## Canonical Outputs (READ-ONLY)
StoryEngine MAY produce the following outputs:
- generation_result
- story_trace
- revision_context

Outputs MUST NOT be written back to payload_v3.

## Hard Red Lines (HARD)
- ❌ StoryEngine MUST NOT invoke Orchestrator
- ❌ StoryEngine MUST NOT invoke Evaluator
- ❌ StoryEngine MUST NOT write back to payload_v3
- ❌ StoryEngine MUST NOT bypass canonical workflow
- ❌ StoryEngine MUST NOT introduce non-deterministic branches

## Canonical Source Declaration
Canonical source of StoryEngine inputs is Orchestrator v3 outputs.

## Determinism Contract
StoryEngine execution MUST be deterministic and replayable.
