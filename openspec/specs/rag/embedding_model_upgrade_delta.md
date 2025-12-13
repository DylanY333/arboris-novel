# Embedding Model Upgrade Delta (NS-RAG-001-Delta-EmbedUpgrade)

## Context
- Spec-only governance to upgrade the local embedding model while preventing index contamination and dimension mismatches.
- No code, schema, ingestion, or CI changes are authorized by this delta.

## Current Default
- Model: `bge-small-zh-v1.5`
- Vector size: `512`

## Target Model
- Model: `bge-large-zh-v1.5`
- Vector size: `1024`

## Environment Variables (SSOT)
- `EMBEDDING_PROVIDER` - canonical provider identifier for the active embedding runtime.
- `EMBEDDING_MODEL` - canonical model name; defaults to `bge-small-zh-v1.5` and upgrades to `bge-large-zh-v1.5` under this delta.
- `EMBEDDING_MODEL_VECTOR_SIZE` - canonical embedding dimensionality; defaults to `512` and MUST be set to `1024` when the target model is activated.

## ADDED Requirements
### Requirement: Embedding-Env-SSOT
The embedding runtime MUST source its provider/model/dimension solely from `EMBEDDING_PROVIDER`, `EMBEDDING_MODEL`, and `EMBEDDING_MODEL_VECTOR_SIZE`, with defaults of (`bge-small-zh-v1.5`, `512`) and upgrade targets of (`bge-large-zh-v1.5`, `1024`) declared in this spec.

#### Scenario: Env declares upgrade intent
- **GIVEN** the RAG pipeline is prepared to switch embeddings
- **WHEN** `EMBEDDING_MODEL=bge-large-zh-v1.5` and `EMBEDDING_MODEL_VECTOR_SIZE=1024` are set alongside a valid `EMBEDDING_PROVIDER`
- **THEN** the embedding runtime SHALL treat these env vars as the single source of truth for model selection and dimensionality

### Requirement: Embedding-Dimension-Compatibility
Embedding dimension mismatches MUST be blocked: 512-dimension indices SHALL NOT be read with 1024-dimension embeddings, and 1024-dimension indices SHALL NOT be read with 512-dimension embeddings; mixed writes are forbidden.

#### Scenario: Old index rejected with new embeddings
- **GIVEN** an existing index built with 512-dimension vectors
- **WHEN** queries are issued using 1024-dimension embeddings
- **THEN** the system MUST reject the request or route it away from the 512 index, preventing mixed-dimension access

### Requirement: Embedding-Migration-Index-Rebuild
The upgrade to `bge-large-zh-v1.5` (`1024` dims) MUST use a fresh index namespace or a full rebuild before traffic cutover; silent fallback to the old 512-dimension index is forbidden.

#### Scenario: New namespace enforced before cutover
- **GIVEN** the embedding model is set to `bge-large-zh-v1.5` with `EMBEDDING_MODEL_VECTOR_SIZE=1024`
- **WHEN** preparing the migration plan
- **THEN** a new index namespace or full rebuild MUST be created before enabling queries, and any automatic fallback to the 512-dimension index MUST be disabled

### Requirement: Embedding-Rollback-Isolation
Rollback MUST switch embeddings back to `bge-small-zh-v1.5` with `EMBEDDING_MODEL_VECTOR_SIZE=512` and route exclusively to the 512-dimension index; 1024-dimension indices SHALL NOT be used with 512-dimension embeddings during rollback.

#### Scenario: Rollback routes to legacy index only
- **GIVEN** a rollback is initiated after the upgrade
- **WHEN** `EMBEDDING_MODEL` is reset to `bge-small-zh-v1.5` and `EMBEDDING_MODEL_VECTOR_SIZE` to `512`
- **THEN** traffic MUST be routed only to the legacy 512-dimension index, and access to any 1024-dimension index MUST be blocked

### Requirement: Embedding-Acceptance-Gates
The upgrade SHALL NOT proceed unless (a) the target model path exists, (b) the configured vector size matches the model (`1024` for `bge-large-zh-v1.5`), and (c) the index rebuild or new-namespace strategy is explicitly chosen before implementation.

#### Scenario: Gate blocks incomplete readiness
- **GIVEN** a pre-implementation readiness review for the embedding upgrade
- **WHEN** the model path is missing, or `EMBEDDING_MODEL_VECTOR_SIZE` does not equal the target model dimension, or the index rebuild plan is undefined
- **THEN** the upgrade gate MUST fail and the cutover SHALL be deferred until all three conditions are satisfied

## Follow-up Implementation Tasks (IDs only)
- NS-RAG-001-EmbedUpgrade-Impl
- NS-RAG-001-EmbedUpgrade-QA
