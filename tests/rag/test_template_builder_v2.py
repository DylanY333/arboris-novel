from __future__ import annotations

import copy
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.rag.template_builder_v2 import TemplateRegistry, build_template  # noqa: E402


BASE_KNOWLEDGE: List[Dict[str, Any]] = [
    {
        "id": "k-setup",
        "pattern_features": ["opening-hook", "scene-framing"],
        "hook_patterns": ["soft-hook"],
        "applicability": {"scene_types": ["setup", "confrontation"]},
        "source_refs": [{"source": "prompt-1"}],
    },
    {
        "id": "k-twist",
        "pattern_features": ["twist-signal"],
        "conflict_patterns": ["feint"],
        "applicability": {"scene_types": ["twist"]},
    },
    {
        "id": "k-resolution",
        "pattern_features": ["closure"],
        "pacing_patterns": ["slow-release"],
        "applicability": {"scene_types": ["resolution"]},
    },
]


def _feature_names(template: Dict[str, Any]) -> List[str]:
    names: List[str] = []
    for feat in template.get("pattern_features", []):
        if isinstance(feat, dict):
            names.append(
                str(
                    feat.get("feature")
                    or feat.get("name")
                    or feat.get("label")
                    or feat.get("id")
                    or ""
                )
            )
        else:
            names.append(str(feat))
    return names


def _make_beats() -> List[Dict[str, Any]]:
    return [
        {"beat_id": "b1", "taxonomy": "setup", "offsets": {"start": 0, "end": 20}, "source_refs": [{"seg": 1}]},
        {"beat_id": "b2", "taxonomy": "escalation", "offsets": {"start": 21, "end": 40}},
        {"beat_id": "b3", "taxonomy": "payoff/resolution", "offsets": {"start": 41, "end": 60}},
    ]


def test_build_template_maps_beats_conflict_and_features():
    pattern_payload = {
        "scene_type": "showdown",
        "beats": _make_beats(),
        "conflict_features": [{"taxonomy": "character-vs-character", "normalized_score": 0.82, "gate_state": "strong"}],
        "pattern_features": ["clash", {"feature": "duel", "category": "combat"}],
        "source_refs": [{"novel_id": "n1", "chapter": 7}],
        "ce_signals": {"hook": [{"id": "hook-1"}]},
    }
    knowledge_copy = copy.deepcopy(BASE_KNOWLEDGE)

    template = build_template(pattern_payload, knowledge_copy)

    assert [beat["beat_id"] for beat in template["beats"]] == ["b1", "b2", "b3"]
    assert template["conflict_features"][0]["taxonomy"] == "character-vs-character"
    names = _feature_names(template)
    assert "clash" in names and "duel" in names
    assert "opening-hook" in names  # pulled from knowledge library
    assert template["emotional_valence"]["curve"]
    assert template["source_refs"]
    assert knowledge_copy == BASE_KNOWLEDGE  # inputs not mutated


def test_build_template_covers_multiple_payload_shapes():
    payloads = [
        {
            "scene_type": "setup",
            "beats": _make_beats(),
            "conflict_features": [{"taxonomy": "character-vs-self", "normalized_score": 0.5}],
            "pattern_features": ["intro-foreshadow"],
        },
        {
            "scene_type": "reveal",
            "beats": [{"beat_id": "r1", "taxonomy": "midpoint/turn", "offsets": {"start": 5, "end": 15}}],
            "conflict_signals": [{"taxonomy": "moral_dilemma", "score": 0.61}],
            "pattern_features": ["reversal"],
        },
        {
            "scene_type": "confrontation",
            "beats": [{"beat_id": "c1", "taxonomy": "crisis/drop", "offsets": {"start": 0, "end": 10}}],
            "rule_evaluations": [{"taxonomy_label": "power_imbalance", "normalized_score": 0.7, "gate": "strong"}],
            "pattern_features": ["standoff"],
        },
        {
            "scene_type": "escalation",
            "beats": [{"beat_id": "e1", "taxonomy": "escalation", "offsets": {"start": 0, "end": 8}}],
            "conflict_features": [{"taxonomy": "threat_counteraction", "normalized_score": 0.45, "gate_state": "weak"}],
            "pattern_features": ["pressure"],
        },
        {
            "scene_type": "twist",
            "beats": [{"beat_id": "t1", "taxonomy": "midpoint", "offsets": {"start": 2, "end": 12}}],
            "conflict_features": [{"taxonomy": "betrayal", "normalized_score": 0.66, "gate_state": "strong"}],
            "pattern_features": ["misdirection"],
        },
    ]

    for payload in payloads:
        template = build_template(payload, BASE_KNOWLEDGE)
        assert template["beats"], f"beats should not be empty for {payload['scene_type']}"
        assert template["pattern_features"], "pattern_features should be populated"
        assert template["conflict_features"], "conflict_features should be populated"
        for pf in payload["pattern_features"]:
            assert str(pf) in _feature_names(template)


def test_build_template_handles_missing_sections():
    missing_beats_payload = {
        "scene_type": "resolution",
        "conflict_features": [{"taxonomy": "character-vs-self", "normalized_score": 0.2}],
        "pattern_features": ["closure"],
    }
    template = build_template(missing_beats_payload, BASE_KNOWLEDGE)
    assert template["beats"] == []
    assert template["emotional_valence"]["curve"] == []

    missing_conflict_payload = {
        "scene_type": "setup",
        "beats": _make_beats(),
        "pattern_features": ["exposition"],
    }
    template_no_conflict = build_template(missing_conflict_payload, BASE_KNOWLEDGE)
    assert template_no_conflict["conflict_features"] == []


def test_build_template_is_deterministic_and_registry_round_trip():
    payload = {
        "scene_type": "confrontation",
        "beats": _make_beats(),
        "conflict_features": [{"taxonomy": "power-imbalance", "normalized_score": 0.77, "gate_state": "strong"}],
        "pattern_features": ["clash", "pressure"],
        "source_refs": [{"novel_id": "n2"}],
    }
    knowledge = BASE_KNOWLEDGE

    first = build_template(payload, knowledge)
    second = build_template(payload, knowledge)
    assert first == second
    registry = TemplateRegistry()
    template_id = registry.register_template(first)
    assert registry.get_template(template_id) == first
