from __future__ import annotations

from copy import deepcopy
from typing import Iterable, List

import pytest

from app.services.worldbook.universe_pack_loader import load_pack


def _dump(entities: Iterable) -> List[dict]:
    return [entity.model_dump() for entity in entities]


def _build_single_world_pack() -> dict:
    return {
        "pack_id": "pack-1",
        "pack_type": "single-world",
        "world_id": "aurora",
        "universe_id": "u-1",
        "tags": ["奇幻", "locale:arctic"],
        "rules": {"social_rules": "冰原禮儀", "power_system": "霜息修行"},
        "provenance": {
            "source_files": ["lore.md"],
            "normalization_pipeline_version": "v1",
            "author": "unit-test",
        },
        "entities": [
            {
                "id": "char-1",
                "display_name": "Aerin",
                "entity_type": "character",
                "tags": ["role:mentor"],
                "aliases": ["Aerin the Guide"],
                "ce_signals": {"hook": "Frozen guardian"},
                "relations": [{"target_id": "faction-1", "relation_type": "belongs_to"}],
            },
            {
                "id": "faction-1",
                "display_name": "Frost Guard",
                "entity_type": "faction",
                "tags": ["faction:order"],
                "ce_signals": {"authority": "martial"},
            },
        ],
        "relations": [
            {"source_id": "faction-1", "target_id": "char-1", "relation_type": "allied_with"},
            {"source_id": "char-1", "target_id": "faction-1", "relation_type": "allied_with"},
        ],
    }


def _build_multi_world_pack() -> dict:
    return {
        "pack_id": "pack-77",
        "pack_type": "multi-world",
        "universe_id": "u-constellation",
        "provenance": {
            "source_files": ["src/w1.md", "src/w2.md"],
            "normalization_pipeline_version": "wb-norm-v1.5",
            "captured_at": "2024-01-02T00:00:00Z",
        },
        "worlds": [
            {
                "world_id": "w1",
                "tags": ["奇幻", "locale:forest"],
                "rules": {"social_rules": "Forest rites", "power_system": "Druidic flow"},
                "entities": [
                    {
                        "id": "c1",
                        "display_name": "Arin",
                        "entity_type": "character",
                        "tags": ["role:hero"],
                        "ce_signals": {"hook": "Lost prince"},
                    },
                    {
                        "id": "f1",
                        "display_name": "Verdant Circle",
                        "entity_type": "faction",
                        "tags": ["faction:order"],
                        "ce_signals": {"authority": "council"},
                    },
                ],
                "relations": [{"source_id": "c1", "target_id": "f1", "relation_type": "belongs_to"}],
            },
            {
                "world_id": "w2",
                "tags": ["科幻", "locale:orbital"],
                "rules": {"social_rules": "Station charter", "power_system": "Reactor tech"},
                "entities": [
                    {
                        "id": "c2",
                        "display_name": "Mara",
                        "entity_type": "character",
                        "tags": ["role:villain"],
                        "ce_signals": {"hook": "Exiled admiral"},
                    },
                    {
                        "id": "l2",
                        "display_name": "Orbital Station",
                        "entity_type": "location",
                        "tags": ["locale:orbital"],
                        "ce_signals": {"conflict": "Blockade"},
                    },
                ],
                "relations": [{"source_id": "c2", "target_id": "l2", "relation_type": "located_in"}],
            },
        ],
        "relations": [
            {
                "source_id": "c1",
                "target_id": "c2",
                "relation_type": "enemy_of",
                "source_world_id": "w1",
                "target_world_id": "w2",
            },
            {
                "source_id": "c2",
                "target_id": "c1",
                "relation_type": "enemy_of",
                "source_world_id": "w2",
                "target_world_id": "w1",
            },
        ],
    }


def test_single_world_pack_loads_and_merges_tags() -> None:
    pack = _build_single_world_pack()

    entities = load_pack(pack)
    by_id = {ent.id: ent for ent in entities}

    assert {"char-1", "faction-1"} == set(by_id)

    mentor = by_id["char-1"]
    assert "role:mentor" in mentor.tags
    assert "locale:arctic" in mentor.tags  # merged world tags
    assert mentor.ce_signals == {"hook": "Frozen guardian"}
    assert mentor.relations and mentor.relations[0]["target_id"] == "faction-1"
    assert any(ref.get("ref_id") == "lore.md" for ref in mentor.source_refs or [])
    assert any(ref.get("pack_id") == "pack-1" for ref in mentor.source_refs or [])
    assert getattr(mentor, "world_id", None) == "aurora"
    assert getattr(mentor, "universe_id", None) == "u-1"

    faction = by_id["faction-1"]
    assert "faction:order" in faction.tags
    assert any(rel["relation_type"] == "allied_with" for rel in faction.relations or [])
    assert any(ref.get("pack_id") == "pack-1" for ref in faction.source_refs or [])


def test_multi_world_pack_loads_and_merges_tags() -> None:
    pack = _build_multi_world_pack()

    entities = load_pack(pack)
    by_id = {entity.id: entity for entity in entities}

    assert {"c1", "c2", "f1", "l2"} == set(by_id)
    assert "locale:forest" in by_id["c1"].tags
    assert "role:villain" in by_id["c2"].tags

    # Cross-world symmetric enemy relation is preserved with explicit world scope.
    enemy_edges = [rel for rel in by_id["c1"].relations or [] if rel["relation_type"] == "enemy_of"]
    assert enemy_edges and enemy_edges[0]["target_id"] == "c2"
    assert enemy_edges[0]["source_world_id"] == "w1"
    assert enemy_edges[0]["target_world_id"] == "w2"

    # Provenance is attached for normalization/traceability.
    assert by_id["c1"].provenance["normalization_source"] == "pack"
    assert by_id["c1"].provenance["normalization_pipeline_version"] == "wb-norm-v1.5"
    assert any(ref.get("ref_id") == "src/w1.md" for ref in by_id["c1"].source_refs or [])


def test_fail_closed_on_missing_provenance() -> None:
    pack = _build_multi_world_pack()
    pack["provenance"].pop("normalization_pipeline_version")

    with pytest.raises(ValueError):
        load_pack(pack)


def test_fail_closed_on_invalid_relation_type() -> None:
    pack = _build_multi_world_pack()
    pack["relations"] = [
        {
            "source_id": "c1",
            "target_id": "c2",
            "relation_type": "mentors",
            "source_world_id": "w1",
            "target_world_id": "w2",
        }
    ]

    with pytest.raises(ValueError):
        load_pack(pack)


def test_rejects_duplicate_entities_in_single_world() -> None:
    pack = _build_single_world_pack()
    pack["entities"].append(
        {
            "id": "char-1",
            "display_name": "Duplicate",
            "entity_type": "character",
            "tags": ["role:mentor"],
            "ce_signals": {"hook": "Duplicate"},
        }
    )

    with pytest.raises(ValueError):
        load_pack(pack)


def test_rejects_relation_with_missing_target() -> None:
    pack = _build_single_world_pack()
    pack["relations"] = [{"source_id": "char-1", "target_id": "ghost", "relation_type": "located-in"}]

    with pytest.raises(ValueError):
        load_pack(pack)


def test_deterministic_output_for_same_pack() -> None:
    pack = _build_multi_world_pack()

    first = load_pack(pack)
    second = load_pack(deepcopy(pack))

    assert _dump(first) == _dump(second)
