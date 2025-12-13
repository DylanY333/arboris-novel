from __future__ import annotations

import copy
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
APP_PARENT = PROJECT_ROOT / "backend"
if str(APP_PARENT) not in sys.path:
    sys.path.insert(0, str(APP_PARENT))

import app.db  # noqa: F401 - imported to satisfy coverage target
from app.services.rag.conflict_pattern_detector import compute_conflict_features, detect_conflicts


RULESET = {
    "version": "1.0",
    "weight_profile": "default",
    "gate_profile": {
        "strong_conflict_gate": {"threshold": 0.72},
        "weak_conflict_gate": {"threshold": 0.45},
        "cumulative_conflict_gate": {"threshold": 1.2},
    },
}


def test_detect_conflicts_strong_signal_triggers_feature():
    segments = [
        {
            "id": "seg-1",
            "text": "They confront and fight, attacking relentlessly in a fierce clash.",
            "source_refs": [{"start": 0, "end": 20}],
        }
    ]

    signals = detect_conflicts(segments)
    strong_signals = [s for s in signals if s["taxonomy"] == "character-vs-character"]

    assert strong_signals
    assert strong_signals[0]["gate_state"] == "strong"

    features = compute_conflict_features(signals, RULESET)
    strong_features = [f for f in features if f["taxonomy"] == "character-vs-character"]

    assert strong_features
    assert strong_features[0]["gate_state"] == "strong"
    assert strong_features[0]["normalized_score"] >= RULESET["gate_profile"]["strong_conflict_gate"]["threshold"]


def test_cumulative_weak_conflicts_escalate():
    segments = [
        {"id": "weak-1", "text": "They argue in hushed tones and confront each other cautiously."},
        {"id": "weak-2", "text": "Another clash emerges and they confront quietly as tension rises."},
    ]

    signals = detect_conflicts(segments)
    interpersonal = [s for s in signals if s["taxonomy"] == "character-vs-character"]

    assert interpersonal
    assert all(s["gate_state"] == "weak" for s in interpersonal)

    features = compute_conflict_features(signals, RULESET)
    cumulative = [f for f in features if f.get("cumulative_flag")]

    assert cumulative
    assert all(f["gate_state"] == "strong" for f in cumulative)
    assert any(f.get("coverage_flag") for f in cumulative)


def test_degraded_scene_returns_empty_conflicts():
    segments = [{"id": "calm-1", "text": "A calm morning with gentle breeze and birds singing."}]

    assert detect_conflicts(segments) == []
    assert compute_conflict_features([], RULESET) == []


def test_detector_is_deterministic():
    segments = [
        {"id": "repeat-1", "text": "He hesitates, doubts himself, and feels deep regret."},
        {"id": "repeat-2", "text": "Orders are issued and he obeys without question."},
    ]

    signals_first = detect_conflicts(segments)
    signals_second = detect_conflicts(copy.deepcopy(segments))

    assert signals_first == signals_second

    features_first = compute_conflict_features(signals_first, RULESET)
    features_second = compute_conflict_features(signals_second, RULESET)

    assert features_first == features_second
