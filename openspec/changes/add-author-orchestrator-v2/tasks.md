## 1. Implementation
- [x] 1.1 Add Author Orchestrator v2 service that queries Template Library by scene_type and merges hybrid RAG hits.
- [x] 1.2 Expose `/api/rag/author/scene/v2` with new request/response schemas carrying template_context and hits.
- [x] 1.3 Add unit tests mocking Template Library and asserting response structure and CE/TOON fields.

## 2. Validation
- [x] 2.1 Run unit tests.
- [x] 2.2 Ensure proposal and spec deltas validate with `openspec validate`.
