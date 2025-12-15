# NS-PE-GOLDEN-001 — PromptEngine Golden v1 (SSOT)

## Status
DONE ✅

## Goal
Establish a deterministic, replayable PromptEngine Golden v1 without introducing
any schema / payload / API drift, and pass the global coverage gate (≥85%).

## Deliverables
- Golden file:
  - backend/tests/prompt_engine/golden/prompt_input_v1_minimal.txt
- Golden tests:
  - replay: dump(load(golden)) == golden (byte-for-byte)
  - hash: hash(load(golden)) == hash(build(sample_payload_v3))
- Generator script:
  - scripts/gen_prompt_golden_v1.sh
- Coverage gate:
  - pytest -q backend/tests
  - Total coverage ≥ 85%

## SSOT Evidence
- Final test result:
  - 235 passed, 2 skipped
  - Total coverage: 85.82%
- Determinism confirmed:
  - PromptInput replayable
  - Hash stable under runtime noise

## Known Notes
- pytest.ini enforces global coverage gate; running sub-suites alone may fail coverage.
- httpx/TestClient compatibility issue observed earlier, but final SSOT run is green.

## Conclusion
PromptEngine Golden v1 is stable, deterministic, and approved for long-term archival.
ＥＯＦ
