from __future__ import annotations

from copy import deepcopy

from app.services.worldbook.worldbook_consistency_checker import check_worldbook_consistency


def _base_entity(
    entity_id: str,
    entity_type: str,
    world_id: str,
    *,
    pack_source: str = "pack-1",
    universe_id: str = "u-1",
) -> dict:
    return {
        "id": entity_id,
        "entity_type": entity_type,
        "display_name": f"{entity_type}-{entity_id}",
        "state_version": "v1",
        "updated_at": "2024-01-01T00:00:00Z",
        "world_id": world_id,
        "universe_id": universe_id,
        "normalization_source": "pack",
        "pack_source": pack_source,
        "tags": [],
        "ce_signals": {"hook": "ok"},
        "relations": [],
    }


def test_valid_entities_pass():
    character = _base_entity("char-1", "character", "w-1")
    faction_one = _base_entity("fac-1", "faction", "w-1")
    faction_two = _base_entity("fac-2", "faction", "w-1")

    character["tags"] = ["role:hero"]
    character["relations"] = [{"relation_type": "belongs_to", "target_id": "fac-1"}]

    faction_one["relations"] = [
        {"relation_type": "enemy_of", "target_id": "fac-2"},
    ]
    faction_two["relations"] = [
        {"relation_type": "enemy_of", "target_id": "fac-1"},
    ]

    report = check_worldbook_consistency([character, faction_one, faction_two])

    assert report["errors"] == []
    assert report["warnings"] == []


def test_invalid_entities_report_violations():
    character = _base_entity("char-1", "character", "w-1")
    character["tags"] = ["genre:forbidden"]
    character["ce_signals"] = {"unknown": "x"}
    character["relations"] = [
        {"relation_type": "enemy_of", "target_id": "fac-missing"},
        {"relation_type": "located_in", "target_id": "loc-2"},
    ]

    faction_a = _base_entity("fac-a", "faction", "w-1")
    faction_a["relations"] = [
        {"relation_type": "belongs_to", "target_id": "fac-b"},
        {"relation_type": "enemy_of", "target_id": "fac-b"},
    ]

    faction_b = _base_entity("fac-b", "faction", "w-1")
    faction_b["relations"] = [{"relation_type": "belongs_to", "target_id": "fac-a"}]

    location = _base_entity("loc-2", "location", "w-2")
    item = _base_entity("item-1", "item", "w-1")
    item["origin"] = "loc-2"
    item["current_owner_id"] = "fac-a"

    report = check_worldbook_consistency([character, faction_a, faction_b, location, item])

    error_rules = {(err["rule_id"], err.get("entity_id")) for err in report["errors"]}
    assert ("tags.vocabulary", "char-1") in error_rules
    assert ("ce_signals.invalid_key", "char-1") in error_rules
    assert ("relations.missing_target", "char-1") in error_rules
    assert ("relations.cross_world", "char-1") in error_rules
    assert ("relations.cycle", "fac-a") in error_rules or ("relations.cycle", "fac-b") in error_rules
    assert ("relations.missing_mirror", "fac-a") in error_rules
    assert ("entity.missing_reference", "item-1") in error_rules


def test_checker_is_read_only_and_deterministic():
    entities = [
        _base_entity("char-1", "character", "w-1"),
        _base_entity("fac-1", "faction", "w-1"),
    ]
    entities[0]["relations"] = [{"relation_type": "enemy_of", "target_id": "fac-1"}]
    entities[1]["relations"] = []

    snapshot = deepcopy(entities)
    first = check_worldbook_consistency(entities)
    second = check_worldbook_consistency(entities)

    assert entities == snapshot
    assert first == second
