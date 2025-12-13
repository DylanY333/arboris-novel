from __future__ import annotations

from app.services.ingest.novel_decomp_engine import decompose_novel


def _assert_payload_shape(payload):
    assert "chapters" in payload
    assert "scenes" in payload
    assert "segments" in payload
    assert "metadata" in payload
    assert isinstance(payload["chapters"], list)
    assert isinstance(payload["scenes"], list)
    assert isinstance(payload["segments"], list)
    assert isinstance(payload["metadata"], dict)


def test_short_text_basic_structure():
    raw_text = "A brief prologue sets the tone.\n\nThe journey begins at dawn over the quiet valley."

    payload = decompose_novel(raw_text, novel_id="unit-test")

    _assert_payload_shape(payload)
    assert len(payload["chapters"]) == 1
    assert len(payload["scenes"]) >= 1
    assert len(payload["segments"]) >= 1
    assert payload["metadata"]["chapter_count"] == 1
    assert payload["metadata"]["segmentation_ok"] is True


def test_dialogue_heavy_segments_preserve_conversation():
    raw_text = (
        "\"Hello,\" she whispered.\n\n"
        "\"You came,\" he replied softly.\n\n"
        "\"We don't have much time,\" she said.\n\n"
        "Footsteps echoed down the empty hall as they planned their escape."
    )

    payload = decompose_novel(raw_text)
    _assert_payload_shape(payload)

    assert len(payload["chapters"]) == 1
    assert len(payload["scenes"]) == 1
    assert len(payload["segments"]) == 2

    dialogue_segment = payload["segments"][0]["text"]
    assert "\"Hello,\" she whispered." in dialogue_segment
    assert "\"You came,\" he replied softly." in dialogue_segment
    assert "\"We don't have much time,\" she said." in dialogue_segment


def test_no_title_fallback_produces_reasonable_splits():
    raw_text = (
        "The city stretched endlessly beneath the airship, a web of light and shadow where secrets waited in every alley. "
        "Kara kept her gloved hands on the controls, eyes fixed on the storm ahead.\n\n"
        "No one trusted the Guild anymore, yet their symbols still marked the docks. "
        "She remembered the promises they made and the debt they never paid.\n\n"
        "Below, a bell tolled and the crew tensed. Kara exhaled, steadying herself for the descent."
    )

    payload = decompose_novel(raw_text, language="en")

    _assert_payload_shape(payload)
    assert len(payload["chapters"]) == 1
    assert 1 <= len(payload["scenes"]) <= 3
    assert 1 <= len(payload["segments"]) <= 6
    assert payload["metadata"]["coverage_ratio"] > 0.7
