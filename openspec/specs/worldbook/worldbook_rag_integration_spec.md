# Worldbook × RAG Integration Specification v1

## 1. Purpose and Scope
- Formalize how Worldbook Entity v2 data (CHAR/LOC/FACTION/ITEM) becomes RAG-ready metadata without changing backend code paths.
- Define ingest, query enrichment, and ranking hints that let RAG respect worldbook_context, Template Layer tags, CE signals, and relation graphs.
- Constrain search/filter behaviors (e.g., character-involved scenes) so RAG retrieval remains canon-aware and template-compatible.

## 2. Metadata Mapping Overview
- RAG metadata MUST expose `worldbook_id`, `entity_type`, `display_name`, `aliases[]`, `tags[]`, `ce_signals{}`, and flattened `relations[]` (`relation_type`, `target_id`, `directionality`, `strength`, `source_refs`).
- Tags and CE signals mirror Worldbook Entity v2 controlled vocabularies; Template Layer-compatible prefixes remain intact for downstream binding/rerank.
- Relations are stored both as explicit edges and derived hints (`relation_paths`, `proximity_scores`) to rank documents involving nearby entities (e.g., faction ↔ members ↔ locations).

## 3. RAG Ingest Pipeline (Spec-only)
- Intake sources: story scenes, beats, notebook snippets, evaluator traces; each chunk is annotated with `worldbook_context.entities[]` (denormalized tags/ce_signals), `relation_graph`, `scene_type`, and `selection_reason`.
- Ingestor normalizes entity ids to `worldbook_id` and duplicates Template Layer tags into `rag.tags` for filterable indexes; CE signals are stored as both text summaries and embeddings-safe vectors.
- Relation edges expand to filterable fields (`involves_characters[]`, `involves_factions[]`, `involves_locations[]`, `involves_items[]`) plus `relation_types[]` for conflict/ownership/hostility queries.
- Provenance from Template Layer Glue and StoryEngine (`source_refs`, `worldbook_context_id`, `state_version`) is preserved for audit and reruns.

## 4. Query Enrichment and Ranking Hints
- Query builder consumes `worldbook_context` and `scene_type` to add structured filters (entity ids, tags, relation_types) and soft hints (CE summaries, relation proximity).
- Tag overlap, CE signal similarity, and relation proximity are ranked signals layered atop baseline semantic retrieval; missing hints fall back to semantic-only scoring with a recorded degradation flag.
- Worldbook hints are propagated to Template Layer/Orchestrator as retrieval constraints (`must_match_tags`, `prefer_relations`, `avoid_entities`) to keep generation aligned with canon.

## 5. Search/Filter Constraints
- Character-involved scenes MUST filter by `worldbook_id` or relation reachability (character ↔ faction ↔ location) before semantic rerank.
- Location-gated scenes (e.g., set in a base) require `involves_locations` tag matches and penalize documents lacking matching `locale:` tags.
- Conflict or diplomacy scenes use `relation_types` (`hostile-to`, `alliance`, `owns`) as hard/soft filters depending on scene_type; item-centric scenes anchor on `current_owner_id`/`origin`.

## ADDED Requirements

### Requirement: Worldbook-RAG-Metadata-Mapping
RAG metadata records MUST embed Worldbook Entity v2 fields (`worldbook_id`, `entity_type`, `display_name`, `aliases`, `tags[]`, `ce_signals{}`, `relations[]`) and expose relation-derived filter fields (`involves_characters[]`, `involves_factions[]`, `involves_locations[]`, `involves_items[]`, `relation_types[]`) while preserving Template Layer tag prefixes.

#### Scenario: Mapping a mentor in a rebel city
- **WHEN** a `character` entity with `tags=[role:mentor, faction:rebels]`, `ce_signals` (hook/conflict anchors), and relations (`member-of` faction, `located-in` city) is ingested
- **THEN** the RAG metadata SHALL store the worldbook_id, tags, ce_signals, and relations, populate `involves_factions` with the faction id, `involves_locations` with the city id, and keep `role:mentor` available as a filterable tag

### Requirement: Worldbook-Context-Ingest
The RAG ingest pipeline MUST attach `worldbook_context.entities[]`, `relation_graph`, `scene_type`, and `selection_reason` to each indexed chunk, normalizing ids to `worldbook_id` and duplicating tags/ce_signals into filterable metadata and vector-friendly fields with provenance (`worldbook_context_id`, `source_refs`, `state_version`).

#### Scenario: Ingesting a scene beat with context slice
- **WHEN** a scene beat referencing a faction raid is ingested with `worldbook_context` containing the active faction, target location, and a hero character
- **THEN** the pipeline SHALL write metadata that marks those entity ids in `involves_factions`/`involves_locations`/`involves_characters`, store their tags and ce_signals as filters/hints, and record `scene_type` and `selection_reason` for rerank

### Requirement: Worldbook-Query-Enrichment
Query construction MUST use available `worldbook_context` to add structured filters (entity ids, tags, relation_types) and soft hints (CE summaries, relation proximity) before issuing RAG search, degrading gracefully to semantic-only retrieval when hints are absent while flagging the degraded mode.

#### Scenario: Character-focused retrieval with fallback
- **WHEN** StoryEngine requests a `reveal` scene involving a specific character and faction but lacks CE summaries for that character
- **THEN** the query builder SHALL filter by the character id and faction tag, apply relation proximity hints if present, and, if CE signals are missing, run semantic retrieval with a degradation flag while still honoring the hard filters

### Requirement: Worldbook-Ranking-Hints
RAG ranking MUST incorporate worldbook signals by boosting results with high tag overlap, matching relation_types (e.g., `hostile-to` for conflict scenes), and CE similarity to `worldbook_context.hints`, while penalizing documents that contradict worldbook constraints (`avoid_entities`, mismatched faction).

#### Scenario: Rerank favors canon-consistent hits
- **WHEN** search returns three snippets for a confrontation scene and only one matches both `locale:arctic` and a `hostile-to` relation between the active factions
- **THEN** the ranking stage SHALL boost that snippet above others, demote snippets lacking the relation match, and annotate the score with tag/relations contributions

### Requirement: Worldbook-Scene-Constraint-Rules
Scene-type-aware constraints MUST be applied: character-involved scenes require `involves_characters` or reachable relations; location-gated scenes require matching `involves_locations` and `locale:` tags; conflict/diplomacy scenes use `relation_types` as eligibility gates; item-centric scenes require `involves_items` or `current_owner_id` alignment.

#### Scenario: Enforcing character involvement
- **WHEN** a `confrontation` scene asks for Character A in City X
- **THEN** retrieval SHALL enforce that results include Character A directly or via relations (e.g., member-of faction stationed in City X), reject hits without that involvement, and only then apply semantic rerank on the filtered set

## Builder Task Summary
- Define the RAG metadata schema that embeds Worldbook ids/tags/ce_signals/relations and derived involvement fields.
- Specify ingest rules that copy `worldbook_context` slices (entities, relation_graph, scene_type, selection_reason, provenance) into RAG indexable metadata.
- Describe query enrichment and ranking behaviors that use worldbook filters/hints, including scene-type constraint rules for characters, locations, factions, and items.
