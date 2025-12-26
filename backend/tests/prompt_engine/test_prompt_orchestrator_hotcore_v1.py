import hashlib

import pytest

from app.services.prompt_engine import prompt_orchestrator_hotcore_v1 as orchestrator


def _hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def test_happy_path_deterministic_blocks():
    payload_v3 = {
        "scene_type": "scene",
        "template_context": {"scene_type": "scene"},
        "orchestrator_context": {"rag_hits": []},
        "evaluator_context": {"scores": {}},
    }

    first = orchestrator.build_prompt_blocks(payload_v3=payload_v3)
    second = orchestrator.build_prompt_blocks(payload_v3=payload_v3)

    assert first == second
    assert first["ok"] is True
    blocks = first["blocks"]
    assert isinstance(blocks, list)
    assert len(blocks) == 3
    for block in blocks:
        assert set(block.keys()) == {"block_type", "content", "source", "sha256"}
        assert block["sha256"] == _hash(block["content"])


def test_missing_hot_core_graceful_fail(monkeypatch, tmp_path):
    missing = tmp_path / "missing_index.json"
    monkeypatch.setattr(orchestrator, "HOT_CORE_INDEX_PATH", missing)

    result = orchestrator.build_prompt_blocks(payload_v3={"scene_type": "scene"})

    assert result["ok"] is False
    assert result["error"] in {"missing_hot_core", "invalid_hot_core_json"}
    assert result["blocks"] == []
