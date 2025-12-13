from __future__ import annotations

import argparse
import copy
import json
import sys
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple

from .universe_pack_loader import (
    ALLOWED_CE_KEYS,
    ALLOWED_ENTITY_TYPES,
    ALLOWED_TAG_PREFIXES,
    HIERARCHICAL_RELATIONS,
    RELATION_COMPATIBILITY,
    RELATION_SYNONYMS,
    RELATION_TYPES,
    SYMMETRIC_RELATIONS,
)

Issue = Dict[str, Any]
Report = Dict[str, List[Issue]]


def _as_readonly_dict(entity: Any) -> Dict[str, Any]:
    if isinstance(entity, Mapping):
        return copy.deepcopy(entity)
    if hasattr(entity, "model_dump"):
        return copy.deepcopy(entity.model_dump())  # type: ignore[call-arg]
    if hasattr(entity, "__dict__"):
        return copy.deepcopy(vars(entity))
    raise TypeError("worldbook entity must be a mapping or pydantic model")


def _issue(
    rule_id: str,
    message: str,
    *,
    entity_id: str | None = None,
    relation: Dict[str, Any] | None = None,
    context: Dict[str, Any] | None = None,
) -> Issue:
    issue: Issue = {"rule_id": rule_id, "message": message}
    if entity_id:
        issue["entity_id"] = entity_id
    if relation:
        issue["relation"] = relation
    if context:
        issue["context"] = context
    return issue


def _normalize_relation_type(rel_type: Any) -> str:
    if not isinstance(rel_type, str):
        return ""
    rel_type = rel_type.strip()
    return RELATION_SYNONYMS.get(rel_type, rel_type)


def _hierarchy_edge(relation_type: str, source_id: str, target_id: str) -> Tuple[str, str]:
    if relation_type in {"belongs_to", "located_in", "part_of", "descendant_of"}:
        return source_id, target_id
    if relation_type == "ancestor_of":
        return target_id, source_id
    return source_id, target_id


def _dedupe_sorted(issues: List[Issue]) -> List[Issue]:
    return sorted(
        issues,
        key=lambda item: (
            item.get("rule_id") or "",
            item.get("entity_id") or "",
            item.get("message") or "",
        ),
    )


def check_worldbook_consistency(
    entities: Sequence[Any],
    *,
    allow_concept: bool = False,
) -> Report:
    report: Report = {"errors": [], "warnings": []}
    if entities is None:
        return report

    allowed_entity_types = set(ALLOWED_ENTITY_TYPES)
    if allow_concept:
        allowed_entity_types.add("concept")

    entity_dicts: List[Dict[str, Any]] = []
    for entity in entities:
        entity_dicts.append(_as_readonly_dict(entity))

    entity_index: Dict[str, Dict[str, Any]] = {}
    seen_ids: set[str] = set()

    for raw in entity_dicts:
        entity_id_raw = raw.get("id")
        entity_id = str(entity_id_raw).strip() if entity_id_raw is not None else ""
        entity_type = str(raw.get("entity_type") or "").strip()
        world_id = str(raw.get("world_id") or "").strip()
        universe_id = str(raw.get("universe_id") or "").strip()
        provenance = raw.get("provenance") if isinstance(raw.get("provenance"), dict) else {}
        normalization_source = raw.get("normalization_source") or provenance.get("normalization_source")
        pack_source = raw.get("pack_source") or provenance.get("pack_source") or provenance.get("universe_pack_id")

        required_fields: Iterable[Tuple[str, Any]] = (
            ("id", entity_id),
            ("entity_type", entity_type),
            ("display_name", raw.get("display_name")),
            ("state_version", raw.get("state_version")),
            ("updated_at", raw.get("updated_at")),
            ("world_id", world_id or provenance.get("world_id")),
            ("normalization_source", normalization_source),
            ("pack_source", pack_source),
        )
        for field_name, value in required_fields:
            if value is None or (isinstance(value, str) and not str(value).strip()):
                report["errors"].append(
                    _issue(
                        "entity.required_fields",
                        f"missing required field '{field_name}'",
                        entity_id=entity_id or None,
                    )
                )

        if entity_id:
            if entity_id in seen_ids:
                report["errors"].append(
                    _issue("entity.duplicate_id", "duplicate entity id detected", entity_id=entity_id)
                )
            else:
                seen_ids.add(entity_id)
                entity_index[entity_id] = {
                    "entity_type": entity_type,
                    "world_id": world_id,
                    "universe_id": universe_id,
                }

        if entity_type and entity_type not in allowed_entity_types:
            report["errors"].append(
                _issue("entity.invalid_type", f"entity_type '{entity_type}' is not allowed", entity_id=entity_id or None)
            )

        tags = raw.get("tags") or []
        if not isinstance(tags, list):
            report["errors"].append(
                _issue("tags.vocabulary", "tags must be a list", entity_id=entity_id or None)
            )
        else:
            seen_tag_set: set[str] = set()
            for tag in tags:
                if not isinstance(tag, str) or not tag.strip():
                    report["errors"].append(
                        _issue("tags.vocabulary", "tags must be non-empty strings", entity_id=entity_id or None)
                    )
                    continue
                clean_tag = tag.strip()
                if ":" in clean_tag:
                    prefix = clean_tag.split(":", 1)[0]
                    if prefix not in ALLOWED_TAG_PREFIXES:
                        report["errors"].append(
                            _issue(
                                "tags.vocabulary",
                                f"tag prefix '{prefix}' is not allowed",
                                entity_id=entity_id or None,
                            )
                        )
                if clean_tag in seen_tag_set:
                    report["warnings"].append(
                        _issue(
                            "tags.duplicates",
                            f"duplicate tag '{clean_tag}' detected",
                            entity_id=entity_id or None,
                        )
                    )
                seen_tag_set.add(clean_tag)

        ce_signals = raw.get("ce_signals")
        if ce_signals is not None:
            if not isinstance(ce_signals, dict):
                report["errors"].append(
                    _issue("ce_signals.invalid_key", "ce_signals must be an object", entity_id=entity_id or None)
                )
            else:
                for key, value in ce_signals.items():
                    if key not in ALLOWED_CE_KEYS:
                        report["errors"].append(
                            _issue(
                                "ce_signals.invalid_key",
                                f"ce_signals key '{key}' is not allowed",
                                entity_id=entity_id or None,
                            )
                        )
                    if value is None:
                        report["errors"].append(
                            _issue(
                                "ce_signals.invalid_key",
                                f"ce_signals['{key}'] cannot be null",
                                entity_id=entity_id or None,
                            )
                        )

    relation_records: List[Tuple[str, str, str, Dict[str, Any]]] = []
    hierarchy_edges_by_world: Dict[str, List[Tuple[str, str]]] = {}

    for raw in entity_dicts:
        entity_id = str(raw.get("id") or "").strip()
        entity_type = str(raw.get("entity_type") or "").strip()
        entity_world = str(raw.get("world_id") or "").strip()
        relations = raw.get("relations") or []
        if relations is None:
            continue
        if not isinstance(relations, list):
            report["errors"].append(
                _issue("relations.invalid_type", "relations must be a list", entity_id=entity_id or None)
            )
            continue

        for rel in relations:
            if not isinstance(rel, dict):
                report["errors"].append(
                    _issue(
                        "relations.invalid_type",
                        "relation entry must be an object",
                        entity_id=entity_id or None,
                    )
                )
                continue

            rel_type = _normalize_relation_type(rel.get("relation_type") or rel.get("type"))
            target_id_raw = rel.get("target_id") or rel.get("target")
            source_id_raw = rel.get("source_id") or rel.get("source") or entity_id
            source_id = str(source_id_raw).strip() if source_id_raw is not None else ""
            target_id = str(target_id_raw).strip() if target_id_raw is not None else ""

            relation_ctx = {
                "relation_type": rel_type,
                "source_id": source_id or None,
                "target_id": target_id or None,
            }
            if not rel_type or rel_type not in RELATION_TYPES:
                report["errors"].append(
                    _issue(
                        "relations.invalid_type",
                        f"relation_type '{rel_type or rel.get('relation_type')}' is not allowed",
                        entity_id=entity_id or None,
                        relation=relation_ctx,
                    )
                )
                continue

            if not target_id:
                report["errors"].append(
                    _issue(
                        "relations.missing_target",
                        "relation missing target_id",
                        entity_id=entity_id or None,
                        relation=relation_ctx,
                    )
                )
                continue

            if not source_id:
                report["errors"].append(
                    _issue(
                        "relations.missing_target",
                        "relation missing source_id",
                        entity_id=entity_id or None,
                        relation=relation_ctx,
                    )
                )
                continue

            source_meta = entity_index.get(source_id)
            target_meta = entity_index.get(target_id)
            if source_meta is None or target_meta is None:
                missing_id = target_id if target_meta is None else source_id
                report["errors"].append(
                    _issue(
                        "relations.missing_target",
                        f"relation endpoint '{missing_id}' not found",
                        entity_id=entity_id or None,
                        relation=relation_ctx,
                    )
                )
                continue

            pairing = (source_meta["entity_type"], target_meta["entity_type"])
            if pairing not in RELATION_COMPATIBILITY.get(rel_type, set()):
                report["errors"].append(
                    _issue(
                        "relations.invalid_pairing",
                        f"relation '{rel_type}' not compatible with {pairing}",
                        entity_id=entity_id or None,
                        relation=relation_ctx,
                    )
                )

            if rel_type in SYMMETRIC_RELATIONS and source_id == target_id:
                report["errors"].append(
                    _issue(
                        "relations.self_loop",
                        f"symmetric relation '{rel_type}' cannot reference itself",
                        entity_id=entity_id or None,
                        relation=relation_ctx,
                    )
                )

            source_world = source_meta.get("world_id") or ""
            target_world = target_meta.get("world_id") or ""
            if source_world and target_world and source_world != target_world:
                report["errors"].append(
                    _issue(
                        "relations.cross_world",
                        "relation crosses world boundaries",
                        entity_id=entity_id or None,
                        relation=relation_ctx,
                        context={"source_world_id": source_world, "target_world_id": target_world},
                    )
                )
            relation_records.append((source_id, target_id, rel_type, relation_ctx))

            if rel_type in HIERARCHICAL_RELATIONS:
                child, parent = _hierarchy_edge(rel_type, source_id, target_id)
                if source_world and target_world and source_world == target_world:
                    hierarchy_edges_by_world.setdefault(source_world, []).append((child, parent))

        if entity_type == "character":
            for key, expected_type in (("faction_ids", "faction"), ("home_location_id", "location")):
                ref_value = raw.get(key)
                if ref_value:
                    ids = ref_value if isinstance(ref_value, list) else [ref_value]
                    for ref_id_raw in ids:
                        ref_id = str(ref_id_raw).strip()
                        target_meta = entity_index.get(ref_id)
                        if target_meta is None:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} references missing entity '{ref_id}'",
                                    entity_id=entity_id or None,
                                )
                            )
                        elif target_meta.get("entity_type") != expected_type:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} expects {expected_type} but got '{target_meta.get('entity_type')}'",
                                    entity_id=entity_id or None,
                                )
                            )
                        elif target_meta.get("world_id") != entity_world:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} must stay in world '{entity_world}'",
                                    entity_id=entity_id or None,
                                )
                            )
            inventory_ids = raw.get("inventory_item_ids")
            if inventory_ids:
                ids = inventory_ids if isinstance(inventory_ids, list) else [inventory_ids]
                for ref_id_raw in ids:
                    ref_id = str(ref_id_raw).strip()
                    target_meta = entity_index.get(ref_id)
                    if target_meta is None:
                        report["errors"].append(
                            _issue(
                                "entity.missing_reference",
                                f"inventory_item_ids references missing entity '{ref_id}'",
                                entity_id=entity_id or None,
                            )
                        )
                    elif target_meta.get("entity_type") != "item":
                        report["errors"].append(
                            _issue(
                                "entity.missing_reference",
                                f"inventory_item_ids expects item but got '{target_meta.get('entity_type')}'",
                                entity_id=entity_id or None,
                            )
                        )
                    elif target_meta.get("world_id") != entity_world:
                        report["errors"].append(
                            _issue(
                                "entity.missing_reference",
                                f"inventory_item_ids must stay in world '{entity_world}'",
                                entity_id=entity_id or None,
                            )
                        )
            for forbidden in ("geo", "climate", "ideology", "territories"):
                if raw.get(forbidden) is not None:
                    report["errors"].append(
                        _issue(
                            "entity.type_guard",
                            f"character must not include '{forbidden}'",
                            entity_id=entity_id or None,
                        )
                    )
        elif entity_type == "location":
            for key, expected_type in (("host_faction_ids", "faction"), ("notable_character_ids", "character")):
                ref_value = raw.get(key)
                if ref_value:
                    ids = ref_value if isinstance(ref_value, list) else [ref_value]
                    for ref_id_raw in ids:
                        ref_id = str(ref_id_raw).strip()
                        target_meta = entity_index.get(ref_id)
                        if target_meta is None:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} references missing entity '{ref_id}'",
                                    entity_id=entity_id or None,
                                )
                            )
                        elif target_meta.get("entity_type") != expected_type:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} expects {expected_type} but got '{target_meta.get('entity_type')}'",
                                    entity_id=entity_id or None,
                                )
                            )
                        elif target_meta.get("world_id") != entity_world:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} must stay in world '{entity_world}'",
                                    entity_id=entity_id or None,
                                )
                            )
        elif entity_type == "faction":
            for key, expected_type in (("territories", "location"), ("alliance_edges", "faction")):
                ref_value = raw.get(key)
                if ref_value:
                    ids = ref_value if isinstance(ref_value, list) else [ref_value]
                    for ref_id_raw in ids:
                        ref_id = str(ref_id_raw).strip()
                        target_meta = entity_index.get(ref_id)
                        if target_meta is None:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} references missing entity '{ref_id}'",
                                    entity_id=entity_id or None,
                                )
                            )
                        elif target_meta.get("entity_type") != expected_type:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} expects {expected_type} but got '{target_meta.get('entity_type')}'",
                                    entity_id=entity_id or None,
                                )
                            )
                        elif target_meta.get("world_id") != entity_world:
                            report["errors"].append(
                                _issue(
                                    "entity.missing_reference",
                                    f"{key} must stay in world '{entity_world}'",
                                    entity_id=entity_id or None,
                                )
                            )
            for forbidden in ("geo", "inventory_item_ids"):
                if raw.get(forbidden) is not None:
                    report["errors"].append(
                        _issue(
                            "entity.type_guard",
                            f"faction must not include '{forbidden}'",
                            entity_id=entity_id or None,
                        )
                    )
        elif entity_type == "item":
            for key in ("origin", "current_owner_id"):
                ref_value = raw.get(key)
                if ref_value:
                    ref_id = str(ref_value).strip()
                    target_meta = entity_index.get(ref_id)
                    if target_meta is None:
                        report["errors"].append(
                            _issue(
                                "entity.missing_reference",
                                f"{key} references missing entity '{ref_id}'",
                                entity_id=entity_id or None,
                            )
                        )
                    elif target_meta.get("entity_type") not in {"location", "faction", "character"}:
                        report["errors"].append(
                            _issue(
                                "entity.missing_reference",
                                f"{key} expects location/faction/character but got '{target_meta.get('entity_type')}'",
                                entity_id=entity_id or None,
                            )
                        )
                    elif target_meta.get("world_id") != entity_world:
                        report["errors"].append(
                            _issue(
                                "entity.missing_reference",
                                f"{key} must stay in world '{entity_world}'",
                                entity_id=entity_id or None,
                            )
                        )
            for forbidden in ("geo", "territories"):
                if raw.get(forbidden) is not None:
                    report["errors"].append(
                        _issue(
                            "entity.type_guard",
                            f"item must not include '{forbidden}'",
                            entity_id=entity_id or None,
                        )
                    )
        elif entity_type == "concept":
            for forbidden in (
                "geo",
                "located_in",
                "inventory_item_ids",
                "territories",
                "origin",
                "current_owner_id",
                "home_location_id",
                "faction_ids",
            ):
                if raw.get(forbidden) is not None:
                    report["errors"].append(
                        _issue(
                            "entity.type_guard",
                            f"concept must not include '{forbidden}'",
                            entity_id=entity_id or None,
                        )
                    )

    symmetric_lookup = {(src, tgt, rel_type) for src, tgt, rel_type, _ in relation_records}
    checked_pairs: set[Tuple[str, str, str]] = set()
    for source_id, target_id, rel_type, rel_ctx in relation_records:
        if rel_type not in SYMMETRIC_RELATIONS:
            continue
        ordered_pair = tuple(sorted((source_id, target_id)) + [rel_type])
        if ordered_pair in checked_pairs:
            continue
        mirror = (target_id, source_id, rel_type)
        if mirror not in symmetric_lookup:
            rule = "relations.missing_mirror" if rel_type == "enemy_of" else "relations.allied_with_mirror"
            target_list = report["errors"] if rel_type == "enemy_of" else report["warnings"]
            target_list.append(
                _issue(
                    rule,
                    f"relation '{rel_type}' is missing mirrored edge",
                    entity_id=source_id,
                    relation=rel_ctx,
                )
            )
        checked_pairs.add(ordered_pair)

    for world_id, edges in hierarchy_edges_by_world.items():
        adjacency: Dict[str, List[str]] = {}
        for child, parent in edges:
            adjacency.setdefault(child, []).append(parent)
        temp_mark: set[str] = set()
        perm_mark: set[str] = set()

        def _visit(node: str) -> bool:
            if node in perm_mark:
                return False
            if node in temp_mark:
                return True
            temp_mark.add(node)
            for neighbor in adjacency.get(node, []):
                if _visit(neighbor):
                    return True
            temp_mark.remove(node)
            perm_mark.add(node)
            return False

        for node in list(adjacency.keys()):
            if _visit(node):
                report["errors"].append(
                    _issue("relations.cycle", "hierarchical relations contain a cycle", entity_id=node)
                )
                break

    report["errors"] = _dedupe_sorted(report["errors"])
    report["warnings"] = _dedupe_sorted(report["warnings"])
    return report


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Worldbook consistency checker (NS-WB-013)")
    parser.add_argument("input", nargs="?", help="Path to JSON file containing worldbook entities")
    parser.add_argument("--allow-concept", action="store_true", help="Allow concept entity type")
    args = parser.parse_args(argv)

    payload: Any
    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            payload = json.load(f)
    else:
        payload = json.load(sys.stdin)

    report = check_worldbook_consistency(payload, allow_concept=args.allow_concept)
    json.dump(report, indent=2, fp=sys.stdout, sort_keys=True)
    print()


if __name__ == "__main__":
    main()
