from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ENGINE_PATH = ROOT / "task_registry/novel_engine_registry_v1.json"
VOICE_PATH = ROOT / "task_registry/voice_registry_v1.json"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_engine_registry_contains_four_seed_families() -> None:
    registry = _load(ENGINE_PATH)
    engines = registry["engines"]
    assert len(engines) == 4
    assert {engine["engine_id"] for engine in engines} == {
        "ENG-EXPLOSIVE-INVESTIGATION",
        "ENG-RULES-COGNITIVE-SURVIVAL",
        "ENG-COMIC-RULE-DISRUPTION",
        "ENG-EMOTIONAL-STATUS-ASCENT",
    }
    for engine in engines:
        assert engine["engine_version"] == "1.0.0"
        assert engine["promotion_source"] == "M14/V4"
        assert engine["compatibility_matrix"]["storypipe"] == ["storypipe_v2"]
        assert engine["required_artifacts"]
        assert engine["chapter_pressure_rules"]
        assert engine["scene_pressure_rules"]
        assert engine["hook_types"]


def test_voice_registry_contains_required_decision_constraints() -> None:
    registry = _load(VOICE_PATH)
    voices = registry["voices"]
    assert len(voices) == 3
    for voice in voices:
        assert voice["voice_signature"]
        assert voice["decision_order"]
        assert voice["conflict_response_order"]
        assert voice["forbidden_behaviors"]
        assert voice["forbidden_decision_patterns"]
