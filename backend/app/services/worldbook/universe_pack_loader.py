from __future__ import annotations

from typing import Any, Dict, Iterable, List, Sequence, Set, Tuple

from ...schemas.story_engine import WorldbookContextEntity

ALLOWED_ENTITY_TYPES = {"character", "location", "faction", "item"}
ALLOWED_TAG_PREFIXES = {"role", "locale", "faction", "item", "tone"}
ALLOWED_CE_KEYS = {"hook", "conflict", "timeline", "authority", "pacing", "stakes"}

# Canonical taxonomy from NS-WB-015
RELATION_SYNONYMS = {
    "member-of": "belongs_to",
    "hostile-to": "enemy_of",
    "alliance": "allied_with",
    "ancestral-to": "ancestor_of",
    "located-in": "located_in",
    "part-of": "part_of",
    "owns": "belongs_to",
}
RELATION_TYPES = {
    "belongs_to",
    "located_in",
    "part_of",
    "enemy_of",
    "allied_with",
    "descendant_of",
    "ancestor_of",
    "created_by",
    "ideology_of",
}
SYMMETRIC_RELATIONS = {"enemy_of", "allied_with"}
HIERARCHICAL_RELATIONS = {"belongs_to", "located_in", "part_of", "descendant_of", "ancestor_of"}

RELATION_COMPATIBILITY: Dict[str, Set[Tuple[str, str]]] = {
    "belongs_to": {
        ("character", "faction"),
        ("item", "faction"),
        ("item", "character"),
        ("faction", "faction"),
    },
    "located_in": {
        ("character", "location"),
        ("faction", "location"),
        ("item", "location"),
        ("location", "location"),
    },
    "part_of": {
        ("location", "location"),
        ("faction", "location"),  # optional territorial nesting per spec
    },
    "enemy_of": {
        ("character", "character"),
        ("character", "faction"),
        ("faction", "character"),
        ("faction", "faction"),
    },
    "allied_with": {
        ("character", "character"),
        ("character", "faction"),
        ("faction", "character"),
        ("faction", "faction"),
    },
    "descendant_of": {("character", "character")},
    "ancestor_of": {("character", "character")},
    "created_by": {
        ("item", "faction"),
        ("item", "character"),
        ("item", "location"),
    },
    "ideology_of": {("concept", "faction")},
}


def _normalize_tags(raw_tags: Sequence[Any], scope: str) -> List[str]:
    if not isinstance(raw_tags, list):
        raise ValueError(f"{scope}: tags must be a list")
    normalized: List[str] = []
    for tag in raw_tags:
        if not isinstance(tag, str):
            raise ValueError(f"{scope}: tag must be a string")
        clean = tag.strip()
        if not clean:
            raise ValueError(f"{scope}: tag cannot be empty")
        if ":" in clean:
            prefix = clean.split(":", 1)[0]
            if prefix not in ALLOWED_TAG_PREFIXES:
                raise ValueError(f"{scope}: tag prefix '{prefix}' is not allowed")
        normalized.append(clean)
    # Deterministic order
    return sorted(dict.fromkeys(normalized))


def _normalize_ce_signals(raw: Dict[str, Any], scope: str) -> Dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError(f"{scope}: ce_signals must be an object")
    for key, value in raw.items():
        if key not in ALLOWED_CE_KEYS:
            raise ValueError(f"{scope}: ce_signals key '{key}' is not allowed")
        if value is None:
            raise ValueError(f"{scope}: ce_signals['{key}'] cannot be null")
    return raw


def _normalize_source_refs(raw: Iterable[Any], scope: str) -> List[Dict[str, Any]]:
    normalized: List[Dict[str, Any]] = []
    for ref in raw or []:
        if isinstance(ref, str):
            normalized.append({"source": ref})
        elif isinstance(ref, dict):
            normalized.append(ref)
        else:
            raise ValueError(f"{scope}: source_refs entries must be strings or objects")
    return normalized


def _merge_provenance(pack_prov: Dict[str, Any], world_prov: Dict[str, Any]) -> Dict[str, Any]:
    merged = dict(pack_prov or {})
    merged.update(world_prov or {})
    return merged


def _validate_provenance(provenance: Dict[str, Any], scope: str) -> None:
    if not isinstance(provenance, dict):
        raise ValueError(f"{scope}: provenance must be an object")
    source_files = provenance.get("source_files")
    pipeline_version = provenance.get("normalization_pipeline_version")
    if not isinstance(source_files, list) or not source_files:
        raise ValueError(f"{scope}: provenance.source_files is required")
    if not all(isinstance(src, str) and src.strip() for src in source_files):
        raise ValueError(f"{scope}: provenance.source_files must be non-empty strings")
    if not isinstance(pipeline_version, str) or not pipeline_version.strip():
        raise ValueError(f"{scope}: provenance.normalization_pipeline_version is required")


def _validate_rules(rules: Any, scope: str) -> None:
    if not isinstance(rules, dict):
        raise ValueError(f"{scope}: rules must be an object with social_rules and power_system")
    if not rules.get("social_rules"):
        raise ValueError(f"{scope}: rules.social_rules is required")
    if not rules.get("power_system"):
        raise ValueError(f"{scope}: rules.power_system is required")


def _build_provenance_payload(
    provenance: Dict[str, Any], *, pack_id: str | None, world_id: str, universe_id: str | None
) -> Dict[str, Any]:
    lineage_refs: List[Dict[str, Any]] = []
    for source_file in provenance.get("source_files", []):
        lineage_refs.append(
            {
                "ref_type": "imported_from",
                "ref_id": source_file,
                "pack_id": pack_id,
                "world_id": world_id,
                "universe_id": universe_id,
                "normalization_pipeline_version": provenance.get("normalization_pipeline_version"),
            }
        )

    payload: Dict[str, Any] = {
        "normalization_source": "pack",
        "normalization_pipeline_version": provenance.get("normalization_pipeline_version"),
        "universe_pack_id": pack_id or universe_id,
        "universe_id": universe_id,
        "ingest_timestamp": provenance.get("captured_at"),
        "lineage_refs": lineage_refs,
    }
    if world_id:
        payload["world_id"] = world_id
    if provenance.get("captured_at"):
        payload["captured_at"] = provenance.get("captured_at")
    if provenance.get("author"):
        payload["author"] = provenance.get("author")
    if provenance.get("notes"):
        payload["notes"] = provenance.get("notes")
    return payload


def _normalize_entity(
    raw: Dict[str, Any],
    *,
    world_tags: List[str],
    entity_ids: Set[str],
    provenance: Dict[str, Any],
    pack_id: str | None,
    world_id: str,
    universe_id: str | None,
) -> WorldbookContextEntity:
    if not isinstance(raw, dict):
        raise ValueError("entity must be an object")
    entity_id = str(raw.get("id") or raw.get("entity_id") or raw.get("worldbook_id") or "").strip()
    if not entity_id:
        raise ValueError("entity id is required")
    if entity_id in entity_ids:
        raise ValueError(f"duplicate entity id '{entity_id}' detected")
    entity_type = str(raw.get("entity_type") or "").strip()
    if entity_type not in ALLOWED_ENTITY_TYPES:
        raise ValueError(f"entity '{entity_id}' has invalid entity_type '{entity_type}'")

    display_name = str(raw.get("display_name") or raw.get("name") or "").strip()
    if not display_name:
        raise ValueError(f"entity '{entity_id}' is missing display_name/name")

    entity_tags = _normalize_tags(raw.get("tags") or [], f"entity '{entity_id}'")
    combined_tags = sorted(dict.fromkeys([*entity_tags, *world_tags]))
    ce_signals = _normalize_ce_signals(raw.get("ce_signals") or {}, f"entity '{entity_id}'")

    aliases_raw = raw.get("aliases") or []
    if aliases_raw is not None and not isinstance(aliases_raw, list):
        raise ValueError(f"entity '{entity_id}': aliases must be a list when provided")
    aliases = [str(alias) for alias in aliases_raw or [] if alias is not None]

    source_refs = _normalize_source_refs(raw.get("source_refs") or [], f"entity '{entity_id}'")
    prov_payload = _build_provenance_payload(provenance, pack_id=pack_id, world_id=world_id, universe_id=universe_id)
    source_refs.extend(prov_payload.get("lineage_refs", []))

    entity_ids.add(entity_id)
    entity = WorldbookContextEntity(
        id=entity_id,
        name=display_name,
        display_name=display_name,
        entity_type=entity_type,
        aliases=aliases,
        tags=combined_tags,
        ce_signals=ce_signals,
        relations=[],
        source_refs=source_refs,
        world_id=world_id,
        universe_id=universe_id,
    )
    # Attach provenance metadata for downstream normalization/ingestion.
    entity.provenance = prov_payload  # type: ignore[attr-defined]
    entity.state_version = raw.get("state_version")  # type: ignore[attr-defined]
    if raw.get("updated_at"):
        entity.updated_at = raw.get("updated_at")  # type: ignore[attr-defined]
    return entity


def _canonical_relation_type(rel_type_raw: Any, scope: str) -> str:
    rel_type = str(rel_type_raw or "").strip()
    if not rel_type:
        raise ValueError(f"{scope}: relation_type is required")
    rel_type = RELATION_SYNONYMS.get(rel_type, rel_type)
    if rel_type not in RELATION_TYPES:
        raise ValueError(f"{scope}: relation_type '{rel_type}' is not allowed")
    return rel_type


def _validate_relation_semantics(
    relation_type: str, source_meta: Dict[str, Any], target_meta: Dict[str, Any], scope: str
) -> None:
    pairing = (source_meta["entity_type"], target_meta["entity_type"])
    if pairing not in RELATION_COMPATIBILITY.get(relation_type, set()):
        raise ValueError(f"{scope}: relation '{relation_type}' is not compatible with {pairing}")
    if relation_type in SYMMETRIC_RELATIONS and source_meta["id"] == target_meta["id"]:
        raise ValueError(f"{scope}: symmetric relation '{relation_type}' cannot be self-referential")


def _validate_world_scope(
    relation_type: str,
    source_meta: Dict[str, Any],
    target_meta: Dict[str, Any],
    scope: str,
    scope_world_id: str | None,
    raw_relation: Dict[str, Any],
) -> None:
    source_world = source_meta["world_id"]
    target_world = target_meta["world_id"]
    if scope_world_id and (source_world != scope_world_id or target_world != scope_world_id):
        raise ValueError(f"{scope}: relations must stay within world '{scope_world_id}'")
    if relation_type in HIERARCHICAL_RELATIONS and source_world != target_world:
        raise ValueError(f"{scope}: hierarchical relation '{relation_type}' cannot cross worlds")
    if source_world != target_world:
        raw_source_world = str(raw_relation.get("source_world_id") or "").strip()
        raw_target_world = str(raw_relation.get("target_world_id") or "").strip()
        if not raw_source_world or not raw_target_world:
            raise ValueError(f"{scope}: cross-world relations must declare source_world_id/target_world_id")
        if raw_source_world != source_world or raw_target_world != target_world:
            raise ValueError(f"{scope}: world scope mismatch for relation endpoints")


def _normalize_relation(
    rel: Dict[str, Any],
    *,
    entity_lookup: Dict[str, Dict[str, Any]],
    default_source_id: str | None,
    scope: str,
    scope_world_id: str | None,
) -> Dict[str, Any]:
    if not isinstance(rel, dict):
        raise ValueError(f"{scope}: relation must be an object")

    relation_type = _canonical_relation_type(rel.get("relation_type") or rel.get("type"), scope)
    target_raw = rel.get("target_id") or rel.get("target")
    if target_raw is None:
        raise ValueError(f"{scope}: relation missing target_id")
    target_id = str(target_raw).strip()
    if target_id not in entity_lookup:
        raise ValueError(f"{scope}: relation target_id '{target_id}' not found in entities")

    source_raw = rel.get("source_id") or rel.get("source")
    source_id = str(source_raw).strip() if source_raw is not None else default_source_id
    if not source_id or source_id not in entity_lookup:
        raise ValueError(f"{scope}: relation source_id '{source_id}' not found in entities")

    source_meta = entity_lookup[source_id]
    target_meta = entity_lookup[target_id]
    _validate_relation_semantics(relation_type, source_meta, target_meta, scope)
    _validate_world_scope(relation_type, source_meta, target_meta, scope, scope_world_id, rel)

    normalized = dict(rel)
    normalized["relation_type"] = relation_type
    normalized["source_id"] = source_id
    normalized["target_id"] = target_id
    if source_meta["world_id"] != target_meta["world_id"]:
        normalized["source_world_id"] = source_meta["world_id"]
        normalized["target_world_id"] = target_meta["world_id"]
    return normalized


def _hierarchy_edge(relation_type: str, source_id: str, target_id: str) -> Tuple[str, str]:
    if relation_type in {"belongs_to", "located_in", "part_of", "descendant_of"}:
        return source_id, target_id
    if relation_type == "ancestor_of":
        return target_id, source_id
    return source_id, target_id


def _assert_acyclic(edges: List[Tuple[str, str]], scope: str) -> None:
    adjacency: Dict[str, List[str]] = {}
    for child, parent in edges:
        adjacency.setdefault(child, []).append(parent)

    temp_mark: Set[str] = set()
    perm_mark: Set[str] = set()

    def visit(node: str) -> None:
        if node in perm_mark:
            return
        if node in temp_mark:
            raise ValueError(f"{scope}: hierarchical relations contain a cycle")
        temp_mark.add(node)
        for neighbor in adjacency.get(node, []):
            visit(neighbor)
        temp_mark.remove(node)
        perm_mark.add(node)

    for node in list(adjacency.keys()):
        visit(node)


def load_pack(pack_json: Dict[str, Any]) -> List[WorldbookContextEntity]:
    """
    Read a Universe Pack JSON payload, validate, and emit WorldbookEntity v2 instances.
    Fail-closed on any validation error.
    """
    if not isinstance(pack_json, dict):
        raise ValueError("pack_json must be a dict")

    pack_type = pack_json.get("pack_type")
    if pack_type not in {"single-world", "multi-world"}:
        raise ValueError("pack_type must be 'single-world' or 'multi-world'")

    pack_id = str(pack_json.get("pack_id") or pack_json.get("id") or "").strip() or None
    universe_id = str(pack_json.get("universe_id") or "").strip() or None
    if pack_type == "multi-world" and not universe_id:
        raise ValueError("multi-world packs require universe_id")

    pack_provenance = pack_json.get("provenance") or {}
    _validate_provenance(pack_provenance, "pack")

    worlds: List[Dict[str, Any]] = []
    if pack_type == "single-world":
        if pack_json.get("worlds"):
            raise ValueError("single-world packs cannot include worlds[]")
        world_id = str(pack_json.get("world_id") or "").strip()
        if not world_id:
            raise ValueError("single-world packs require world_id")
        rules = pack_json.get("rules")
        _validate_rules(rules or {}, f"world '{world_id}'")
        worlds.append(
            {
                "world_id": world_id,
                "tags": pack_json.get("tags") or [],
                "relations": pack_json.get("relations") or [],
                "entities": pack_json.get("entities") or [],
                "provenance": pack_json.get("provenance") or {},
                "rules": rules or {},
            }
        )
    else:
        world_blocks = pack_json.get("worlds")
        if not isinstance(world_blocks, list) or not world_blocks:
            raise ValueError("multi-world packs require non-empty worlds[]")
        seen_world_ids: Set[str] = set()
        for block in world_blocks:
            if not isinstance(block, dict):
                raise ValueError("each world entry must be an object")
            world_id = str(block.get("world_id") or "").strip()
            if not world_id:
                raise ValueError("each world entry requires world_id")
            if world_id in seen_world_ids:
                raise ValueError(f"duplicate world_id '{world_id}' detected")
            seen_world_ids.add(world_id)
            rules = block.get("rules")
            _validate_rules(rules or {}, f"world '{world_id}'")
            worlds.append(
                {
                    "world_id": world_id,
                    "tags": block.get("tags") or [],
                    "relations": block.get("relations") or [],
                    "entities": block.get("entities") or [],
                    "provenance": block.get("provenance") or {},
                    "rules": rules or {},
                }
            )

    if not worlds:
        raise ValueError("pack must contain at least one world")

    entity_ids: Set[str] = set()
    ordered_entities: List[WorldbookContextEntity] = []
    entity_lookup: Dict[str, Dict[str, Any]] = {}
    entity_raw_relations: Dict[str, List[Dict[str, Any]]] = {}

    for world in worlds:
        world_id = str(world.get("world_id") or "").strip()
        world_tags = _normalize_tags(world.get("tags") or [], f"world '{world_id}'")
        world_prov = _merge_provenance(pack_provenance, world.get("provenance") or {})
        _validate_provenance(world_prov, f"world '{world_id}' provenance")

        entities_block = world.get("entities")
        if not isinstance(entities_block, list) or not entities_block:
            raise ValueError(f"world '{world_id}': entities[] is required")

        for raw_entity in entities_block:
            entity_world_override = str(raw_entity.get("world_id") or "").strip()
            if entity_world_override and entity_world_override != world_id:
                raise ValueError(f"entity '{raw_entity.get('id')}' world_id mismatch with container '{world_id}'")
            entity = _normalize_entity(
                raw_entity,
                world_tags=world_tags,
                entity_ids=entity_ids,
                provenance=world_prov,
                pack_id=pack_id,
                world_id=world_id,
                universe_id=universe_id,
            )
            entity_lookup[entity.id] = {
                "id": entity.id,
                "entity_type": entity.entity_type,
                "world_id": world_id,
            }
            ordered_entities.append(entity)
            entity_raw_relations[entity.id] = list(raw_entity.get("relations") or [])

    all_relations: List[Dict[str, Any]] = []
    # World-level relations must stay within the world block.
    for world in worlds:
        world_id = str(world.get("world_id") or "").strip()
        for rel in world.get("relations") or []:
            normalized = _normalize_relation(
                rel,
                entity_lookup=entity_lookup,
                default_source_id=None,
                scope=f"world '{world_id}' relations",
                scope_world_id=world_id,
            )
            all_relations.append(normalized)

    # Pack-level relations (multi-world) may include cross-world edges with explicit scope.
    pack_relations = [] if pack_type == "single-world" else pack_json.get("relations") or []
    for rel in pack_relations:
        normalized = _normalize_relation(
            rel,
            entity_lookup=entity_lookup,
            default_source_id=None,
            scope="pack relations",
            scope_world_id=None,
        )
        all_relations.append(normalized)

    # Entity-level relations.
    for entity_id, rels in entity_raw_relations.items():
        for rel in rels:
            normalized = _normalize_relation(
                rel,
                entity_lookup=entity_lookup,
                default_source_id=entity_id,
                scope=f"entity '{entity_id}' relations",
                scope_world_id=None,
            )
            all_relations.append(normalized)

    # Symmetry enforcement for taxonomy-defined symmetric relations.
    symmetric_pairs = {(rel["source_id"], rel["target_id"], rel["relation_type"]) for rel in all_relations}
    for rel in list(all_relations):
        if rel["relation_type"] in SYMMETRIC_RELATIONS:
            mirror = (rel["target_id"], rel["source_id"], rel["relation_type"])
            if mirror not in symmetric_pairs:
                raise ValueError(
                    f"relation '{rel['relation_type']}' between '{rel['source_id']}' and '{rel['target_id']}' "
                    "is missing its mirrored edge"
                )

    # Hierarchical cycle detection (per world).
    hierarchy_by_world: Dict[str, List[Tuple[str, str]]] = {}
    for rel in all_relations:
        if rel["relation_type"] in HIERARCHICAL_RELATIONS:
            child, parent = _hierarchy_edge(rel["relation_type"], rel["source_id"], rel["target_id"])
            child_world = entity_lookup[child]["world_id"]
            parent_world = entity_lookup[parent]["world_id"]
            world_key = child_world or parent_world
            if child_world != parent_world:
                raise ValueError(f"hierarchical relation '{rel['relation_type']}' crosses world boundaries")
            hierarchy_by_world.setdefault(world_key, []).append((child, parent))
    for world_key, edges in hierarchy_by_world.items():
        _assert_acyclic(edges, f"world '{world_key}'")

    # Attach relations to entities in deterministic order.
    relations_by_source: Dict[str, List[Dict[str, Any]]] = {}
    for rel in all_relations:
        relations_by_source.setdefault(rel["source_id"], []).append(rel)
    for entity in ordered_entities:
        entity_relations = relations_by_source.get(entity.id, [])
        entity_relations = sorted(
            entity_relations,
            key=lambda r: (r["relation_type"], r["target_id"], r.get("source_world_id") or "", r.get("strength") or ""),
        )
        entity.relations = entity_relations

    return ordered_entities


__all__ = ["load_pack"]
