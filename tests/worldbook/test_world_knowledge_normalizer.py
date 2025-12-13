from __future__ import annotations

from typing import Iterable, List, Sequence

from app.schemas.worldbook import WorldbookEntityBase
from app.services.worldbook.world_knowledge_normalizer import normalize


ALLOWED_TAG_PREFIXES = {"role", "locale", "faction", "item", "tone"}
ALLOWED_RELATION_TYPES = {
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
ALLOWED_CE_KEYS = {"hook", "conflict", "timeline", "authority", "pacing", "stakes"}


def _pick_by_tag(entities: Sequence[WorldbookEntityBase], tag: str) -> WorldbookEntityBase:
    return next(entity for entity in entities if entity.tags and tag in entity.tags)


def _assert_common_shape(entity: WorldbookEntityBase) -> None:
    assert isinstance(entity, WorldbookEntityBase)
    assert entity.tags
    assert all(":" in tag and tag.split(":", 1)[0] in ALLOWED_TAG_PREFIXES for tag in entity.tags)

    data = entity.data or {}
    ce_signals = data.get("ce_signals") or {}
    assert set(ce_signals.keys()).issubset(ALLOWED_CE_KEYS)

    relations = data.get("relations") or []
    for relation in relations:
        assert relation.get("relation_type") in ALLOWED_RELATION_TYPES
        assert relation.get("target_id")

    provenance_refs = data.get("source_refs") or []
    assert any(
        ref.get("normalization_source") and ref.get("normalization_pipeline_version") and ref.get("ingest_timestamp")
        for ref in provenance_refs
    )


def test_normalize_weapon_markdown() -> None:
    weapon_md = """
    # Stormlash
    A thunder-infused blade forged for the Skyguard order. The weapon crackles with lightning reclaimed from the ruins of Helios Vault, held by the Aether Guard.
    """

    entities = normalize(weapon_md)
    weapon = _pick_by_tag(entities, "item:weapon")

    assert weapon.entity_type == "item"
    _assert_common_shape(weapon)
    assert weapon.data.get("ce_signals", {}).get("hook")
    relations = weapon.data.get("relations") or []
    assert any(rel.get("relation_type") == "belongs_to" for rel in relations)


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
    building = _pick_by_tag(entities, "role:stronghold")

    assert building.entity_type == "location"
    _assert_common_shape(building)

    relations = building.data.get("relations") or []
    assert any(rel.get("relation_type") == "located_in" for rel in relations)
    assert any(rel.get("relation_type") == "belongs_to" for rel in relations)


def test_normalize_culture_text() -> None:
    culture_text = """
    The Dawnweave culture thrives in misty forests, allied with the Aurora League and known for ceremonial songs.
    """

    entities = normalize(culture_text)
    culture = _pick_by_tag(entities, "faction:culture")

    assert culture.entity_type == "faction"
    _assert_common_shape(culture)
    ce_signals = culture.data.get("ce_signals") or {}
    assert ce_signals.get("authority") == "institutional"
    relations = culture.data.get("relations") or []
    assert any(rel.get("relation_type") == "allied_with" for rel in relations)


def test_fail_closed_on_ambiguous_text() -> None:
    ambiguous = "A vague note without specifics or categories."
    assert normalize(ambiguous) == []


def test_deterministic_output() -> None:
    payload = """
    # Ember Bastion
    A desert keep guarding caravan routes, controlled by the Sunward Accord.
    """

    first = normalize(payload)
    second = normalize(payload)

    def _dump(entities: Iterable[WorldbookEntityBase]) -> List[dict]:
        return [entity.model_dump() for entity in entities]

    assert _dump(first) == _dump(second)
