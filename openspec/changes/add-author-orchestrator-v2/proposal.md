# Change: Template-aware Author Orchestrator v2

## Why
- WritingDesk needs a template-aware scene orchestrator that can join Template Library signals with RAG hits instead of returning raw chunks only.
- Aligns with Template Library Spec (NS-RAG-041) and StoryEngine glue so StoryEngine can consume beats/valence/pattern features together with retrieved material.

## What Changes
- Add Author Orchestrator v2 service that queries Template Library by scene_type, folds CE/TOON metadata, and merges hybrid RAG hits into a material pack.
- Expose new API route `/api/rag/author/scene/v2` with new request/response schemas carrying template_context plus chunk hits.
- Add tests that mock Template Library and assert response structure and CE/TOON fields.

## Impact
- Affected specs: rag/orchestrator (new), template_library integration points, StoryEngine glue for v2 consumption.
- Affected code: backend rag author services, FastAPI router for rag author, schemas, tests.
