# Module 3 — Orchestrator Canonical Paths v1 (SSOT)

This file freezes the canonical file paths for Module 3 evidence guards.
All paths must exist and be rg-hittable (one path per line).

## CANONICAL_RUNTIME_PATHS
backend/app/services/rag/asr_validator_v1.py
backend/app/services/rag/query_planner_service.py
backend/app/services/rag/material_grouping_service.py
backend/app/services/rag/orchestrator_trace_builder.py
backend/app/services/rag/orchestrator_v3_service.py

## CANONICAL_TEST_PATHS
backend/tests/services/rag/test_asr_validator_v1.py
backend/tests/services/rag/test_query_planner_service.py
backend/tests/services/rag/test_orchestrator_trace_builder.py
backend/tests/test_material_grouping_service.py
