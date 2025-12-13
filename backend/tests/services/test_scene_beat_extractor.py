from __future__ import annotations

import asyncio

from app.services.rag.scene_beat_extractor_service import (
    ALLOWED_TAXONOMY,
    SceneBeatExtractorService,
    SceneSegment,
)


class _StubEmbeddingService:
    async def embed_texts(self, texts):
        return [[(idx + 1) * 0.1 for _ in range(8)] for idx, _ in enumerate(texts)]


def test_extractor_orders_beats_and_taxonomy():
    service = SceneBeatExtractorService(embedding_service=_StubEmbeddingService())
    scene_text = (
        "The hero arrives in the village and meets a guide, calmly preparing for the road ahead.\n\n"
        "Rumors of danger spread and threats mount as villagers argue loudly, tension rises with each warning.\n\n"
        "However, an unexpected map reveals the truth and twists their goal away from the old plan.\n\n"
        "An ambush causes a collapse, the hero fails to hold the bridge and panic spreads as they lose supplies.\n\n"
        "They escape together, resolve the dispute and find closure with a shared reward at dusk."
    )

    result = asyncio.run(service.extract(scene_text=scene_text, ce_signals={}))

    assert result.beats, "beats should not be empty"
    labels = [beat.taxonomy for beat in result.beats]
    assert labels[0] == "setup"
    assert labels[-1] == "payoff/resolution"
    assert all(label in ALLOWED_TAXONOMY for label in labels)
    offsets = [beat.offsets["start"] for beat in result.beats]
    assert offsets == sorted(offsets)
    assert result.gates.embedding_valid
    assert result.gates.signal_sufficient
    assert result.mode == "normal"


def test_extractor_maps_toon_fields_and_lineage():
    segments = [
        SceneSegment(
            segment_id="s1",
            text="Opening hook draws the hero to the tower.",
            offset=0,
            embedding=[0.1, 0.1, 0.1, 0.1],
            cluster_id="c1",
            source_refs=[{"source": "doc1", "chunk": 1}],
        ),
        SceneSegment(
            segment_id="s2",
            text="Pressure escalates with traps that threaten every step.",
            offset=80,
            embedding=[0.2, 0.2, 0.2, 0.2],
            cluster_id="c2",
        ),
        SceneSegment(
            segment_id="s3",
            text="However, a spy reveals the route has changed, flipping the plan.",
            offset=160,
            embedding=[0.3, 0.3, 0.3, 0.3],
            cluster_id="c3",
        ),
        SceneSegment(
            segment_id="s4",
            text="A collapse leaves the hero wounded and nearly defeated.",
            offset=240,
            embedding=[0.4, 0.4, 0.4, 0.4],
            cluster_id="c4",
        ),
        SceneSegment(
            segment_id="s5",
            text="Resolution comes when the code is decoded and allies arrive in time.",
            offset=320,
            embedding=[0.5, 0.5, 0.5, 0.5],
            cluster_id="c5",
        ),
    ]
    ce_signals = {
        "hook": [{"id": "hook-1"}],
        "conflict": [{"id": "conf-1"}],
        "pacing": [{"id": "pace-1"}],
    }
    pattern_payload = {
        "scene_type": "reveal",
        "pattern_features": ["trap", "spy"],
    }
    service = SceneBeatExtractorService(embedding_service=_StubEmbeddingService())

    result = asyncio.run(
        service.extract(
            scene_text=" ".join(seg.text for seg in segments),
            segments=segments,
            pattern_payload=pattern_payload,
            ce_signals=ce_signals,
        )
    )

    assert result.scene_type == "reveal"
    assert result.mode == "normal"
    assert len(result.beats) == 5
    assert any(beat.ce_signals for beat in result.beats)
    assert any(beat.pattern_refs for beat in result.beats)
    assert all(beat.source_refs for beat in result.beats)
    assert result.turns and len(result.turns) == 4
    assert all(t["from"] in ALLOWED_TAXONOMY for t in result.turns)
    assert result.gates.embedding_valid
    assert result.gates.signal_sufficient
    assert result.gates.beat_confident


def test_extractor_handles_empty_scene_gracefully():
    service = SceneBeatExtractorService(embedding_service=_StubEmbeddingService())

    result = asyncio.run(
        service.extract(
            scene_text="",
            segments=None,
            pattern_payload=None,
            ce_signals=None,
        )
    )

    assert result.beats == []
    assert result.turns == []
    assert result.tension_segments == []
    assert result.mode == "degraded"
    assert result.gates.embedding_valid
    assert not result.gates.signal_sufficient
    assert not result.gates.beat_confident
    assert "insufficient_signal_or_segments" in result.gates.reasons
    assert "ce_signals_missing" in result.gates.reasons


def test_extractor_is_deterministic():
    service = SceneBeatExtractorService(embedding_service=_StubEmbeddingService())
    text = (
        "A calm setup invites the crew aboard.\n\n"
        "Threats emerge when rival ships close in.\n\n"
        "However, a twist shows the rival wants an alliance.\n\n"
        "The plan fails once their engines collapse.\n\n"
        "They fix the engines and sail to safety."
    )

    first = asyncio.run(service.extract(scene_text=text, ce_signals={}))
    second = asyncio.run(service.extract(scene_text=text, ce_signals={}))

    assert first.to_dict() == second.to_dict()
