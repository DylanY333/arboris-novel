from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
APP_PARENT = PROJECT_ROOT / "backend"
if str(APP_PARENT) not in sys.path:
    sys.path.insert(0, str(APP_PARENT))

from app.services.rag.scene_beat_extractor import ALLOWED_TAXONOMY, Segment, extract_beats


def test_full_scene_produces_all_canonical_beats():
    segments = [
        Segment(segment_id="s1", text="The expedition gathers supplies and states their goal.", offset=0),
        Segment(
            segment_id="s2",
            text="Pressure rises as the terrain turns rough and threats mount with danger.",
            offset=120,
            signals={"conflict": 0.35},
        ),
        Segment(
            segment_id="s3",
            text="However, a hidden map twist forces a new strategy despite the risk.",
            offset=240,
            signals={"conflict": 0.3},
        ),
        Segment(
            segment_id="s4",
            text="An ambush crashes down with blood and betrayal as alarms blare.",
            offset=360,
            signals={"conflict": 0.8},
        ),
        Segment(segment_id="s5", text="Finally, calm returns as they escape to safety and resolve.", offset=480),
    ]

    beats = extract_beats(segments)
    beat_types = [beat.beat_type for beat in beats]

    assert beat_types == list(ALLOWED_TAXONOMY)
    assert beat_types == sorted(beat_types, key=lambda b: list(ALLOWED_TAXONOMY).index(b))
    assert [beat.start_segment_index for beat in beats] == sorted([beat.start_segment_index for beat in beats])
    assert all(beat.start_segment_index == beat.end_segment_index for beat in beats)


def test_short_scene_returns_partial_beats():
    segments = [
        Segment(segment_id="p1", text="A quiet morning sets the stage for the pair.", offset=0),
        Segment(segment_id="p2", text="They head out together toward the valley.", offset=90),
    ]

    beats = extract_beats(segments)
    beat_types = [beat.beat_type for beat in beats]

    assert beat_types == ["setup", "payoff"]
    assert all(bt in ALLOWED_TAXONOMY for bt in beat_types)


def test_single_segment_degrades_to_setup_only():
    segments = [Segment(segment_id="solo", text="A single vignette of quiet preparation.", offset=0)]

    beats = extract_beats(segments)

    assert len(beats) == 1
    assert beats[0].beat_type == "setup"
    assert beats[0].start_segment_index == 0
    assert beats[0].end_segment_index == 0


def test_dialogue_heavy_scene_avoids_forcing_full_beats():
    segments = [
        Segment(segment_id="d1", text='"We should go now," she whispered softly.', offset=0),
        Segment(segment_id="d2", text='"Are you sure?" he asked, "the night is young."', offset=60),
        Segment(segment_id="d3", text='"Let us move," she insisted, "before the lights fade."', offset=140),
        Segment(segment_id="d4", text='"Finally we rest," they agreed, sharing a calm laugh.', offset=220),
    ]

    beats = extract_beats(segments)
    beat_types = [beat.beat_type for beat in beats]

    assert len(beat_types) <= 4
    assert all(bt in ALLOWED_TAXONOMY for bt in beat_types)
    assert beat_types[-1] == "payoff"


def test_narrative_scene_with_midpoint_turn_prefers_midpoint_label():
    segments = [
        Segment(segment_id="n1", text="They travel quietly through the plains without conflict?", offset=0),
        Segment(
            segment_id="n2",
            text="However, a sudden twist reveals the guide lied to them, but the map remains! The risk is now clear.",
            offset=120,
            signals={"conflict": 0.3},
        ),
        Segment(segment_id="n3", text="They accept the change and resolve to continue together!", offset=240),
    ]

    beats = extract_beats(segments)
    beat_types = [beat.beat_type for beat in beats]

    assert beat_types[0] == "setup"
    assert "midpoint" in beat_types
    assert "crisis" not in beat_types
    assert beat_types[-1] == "payoff"


def test_extractor_is_deterministic_for_same_input():
    segments = [
        Segment(segment_id="r1", text="Opening hook brings two travelers together.", offset=0),
        Segment(segment_id="r2", text="A light disagreement escalates before they reconcile.", offset=90),
        Segment(segment_id="r3", text="Finally, they share a quiet meal overlooking the valley.", offset=180),
    ]

    first = extract_beats(segments)
    second = extract_beats(segments)

    assert [beat.to_dict() for beat in first] == [beat.to_dict() for beat in second]
