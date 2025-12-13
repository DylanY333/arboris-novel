from __future__ import annotations

from typing import Any, Dict, Iterable, List, Sequence

from app.schemas.worldbook import WorldbookEntityBase
from app.services.worldbook.world_knowledge_normalizer import normalize


def _assert_valid_entity(entity: WorldbookEntityBase, expected_type: str) -> None:
    assert isinstance(entity, WorldbookEntityBase)
    assert entity.entity_type == expected_type
    assert isinstance(entity.tags, list) or entity.tags is None

    allowed_data_keys = {"aliases", "ce_signals", "relations", "source_refs", "pending_review"}
    data = entity.data or {}
    assert set(data.keys()).issubset(allowed_data_keys)
    assert isinstance(data.get("ce_signals"), dict)
    assert isinstance(data.get("relations"), list)
    for rel in data.get("relations") or []:
        _assert_relation_shape(rel)


def _assert_relation_shape(relation: Dict[str, Any]) -> None:
    allowed_keys = {"relation_type", "target_id", "target_name", "directionality", "strength", "source_refs"}
    assert set(relation.keys()).issubset(allowed_keys)
    assert relation.get("relation_type")
    assert relation.get("target_id")


def _pick(entities: Sequence[WorldbookEntityBase], entity_type: str) -> WorldbookEntityBase:
    return next(ent for ent in entities if ent.entity_type == entity_type)


def test_normalize_weapon_markdown() -> None:
    weapon_md = """
    # Stormlash
    A thunder-infused blade forged for the Skyguard order. The weapon crackles with lightning reclaimed from the ruins of Helios Vault.
    """

    entities = normalize(weapon_md)
    weapon = _pick(entities, "weapon")

    _assert_valid_entity(weapon, "weapon")
    assert weapon.tags and "domain:weapon" in weapon.tags
    ce_signals = weapon.data.get("ce_signals") or {}
    assert ce_signals.get("hook")
    assert any(rel.get("relation_type") == "member-of" for rel in weapon.data.get("relations") or [])


def test_normalize_building_json() -> None:
    building_json = {
        "entities": [
            {
                "name": "Frostkeep Citadel",
                "type": "building",
                "summary": "Mountain fortress in the city of Glacial Harbor, held by the Northwatch order.",
            }
        ]
    }

    entities = normalize(building_json)
    building = _pick(entities, "building")

    _assert_valid_entity(building, "building")
    relations = building.data.get("relations") or []
    assert any(rel.get("relation_type") == "located-in" and rel.get("target_id") == "glacial-harbor" for rel in relations)
    assert any(rel.get("relation_type") == "member-of" for rel in relations)


def test_normalize_religion_conflict() -> None:
    religion_payload: List[Dict[str, Any]] = [
        {
            "name": "Emberfaith",
            "type": "religion",
            "summary": "A fervent faith worshipping the Ember Star and opposing the Frostkeep order across the arctic wastes.",
        }
    ]

    entities = normalize(religion_payload)
    religion = _pick(entities, "religion")

    _assert_valid_entity(religion, "religion")
    assert religion.tags and "domain:religion" in religion.tags
    ce_signals = religion.data.get("ce_signals") or {}
    assert "conflict" in ce_signals
    relations = religion.data.get("relations") or []
    assert any(rel.get("relation_type") == "hostile-to" for rel in relations)
