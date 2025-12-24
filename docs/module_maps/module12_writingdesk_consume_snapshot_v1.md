# Module 12 — WritingDesk
# Consume Snapshot Contract v1 (SSOT)

Status: ACTIVE
Owner: Architect
Enforcement: MANDATORY

This document freezes the only legal way WritingDesk may consume
E2E snapshots produced by Module 6 (NS-PE-911).

## Snapshot Consume Inputs (READ-ONLY)
WritingDesk may read only the following fields:
- snapshot_id
- snapshot_sha256
- generation_result
- evaluation_preview

## Red Lines (HARD)
❌ WritingDesk MUST NOT invoke PromptEngine
❌ WritingDesk MUST NOT invoke Evaluator
❌ WritingDesk MUST NOT mutate snapshot content
❌ WritingDesk MUST NOT write back to payload_v3
❌ WritingDesk MUST NOT bypass NS-PE-911 E2E FullLoop
WritingDesk MUST NOT bypass E2E FullLoop

## Canonical Source
Canonical source of snapshot is NS-PE-911-E2E-FullLoop-v1

## Determinism Contract
Snapshot consumption MUST be deterministic and replayable
