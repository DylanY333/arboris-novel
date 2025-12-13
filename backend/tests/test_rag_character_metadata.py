from __future__ import annotations

from app.schemas.character_profile import CITAFItem, CITAFv2, CharacterProfile, CharacterStorySignals
from app.schemas.rag import RAGMetadata
from app.services.rag.ingest_metadata_builder import build_ingest_metadata


def _build_profile() -> CharacterProfile:
    return CharacterProfile(
        id="char-001",
        name="Aria",
        tags=["role:mentor"],
        citaf=CITAFv2(
            contradictions=[CITAFItem(label="duty-vs-self", tags=["conflict:duty"])],
            instincts=[CITAFItem(label="protective")],
            triggers=[CITAFItem(label="betrayal", tags=["trigger:betrayal"])],
            aspirations=[CITAFItem(label="freedom")],
            fears=[CITAFItem(label="losing-family")],
        ),
        story_signals=CharacterStorySignals(
            is_protagonist=True,
            importance_level=3,
            pov_weight=2,
            screen_time_level="high",
        ),
    )


def test_ingest_metadata_includes_character_signals() -> None:
    base_metadata = RAGMetadata(
        tags=["world:desert"],
        entity_ids=["loc-1"],
        relations=[{"source_id": "loc-1", "target_id": "char-001", "relation_type": "located-in"}],
        extra={"world_id": "world-9", "source_refs": ["src-1"]},
    )

    enriched = build_ingest_metadata(base_metadata, characters=[_build_profile()])

    assert enriched["character_ids"] == ["char-001"]
    assert set(enriched["citaf_tags"]) == {
        "duty-vs-self",
        "conflict:duty",
        "protective",
        "betrayal",
        "trigger:betrayal",
        "freedom",
        "losing-family",
    }
    assert enriched["story_signals"] == ["protagonist", "importance_level:3", "pov_weight:2", "screen_time_level:high"]

    assert enriched["tags"] == ["world:desert"]
    assert enriched["entity_ids"] == ["loc-1"]
    assert enriched["relations"][0]["relation_type"] == "located-in"
    assert enriched["extra"]["world_id"] == "world-9"


def test_ingest_metadata_without_characters_defaults_to_empty_signals() -> None:
    base_metadata = {"tags": ["lore:base"], "worldbook_entity_ids": ["loc-2"]}

    enriched = build_ingest_metadata(base_metadata, characters=None)

    assert enriched["character_ids"] == []
    assert enriched["citaf_tags"] == []
    assert enriched["story_signals"] == []
    assert enriched["tags"] == ["lore:base"]
    assert enriched["worldbook_entity_ids"] == ["loc-2"]
