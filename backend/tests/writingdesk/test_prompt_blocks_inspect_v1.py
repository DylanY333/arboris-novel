from __future__ import annotations

from app.services.writingdesk.prompt_blocks_inspect_v1 import inspect_prompt_blocks


def test_happy_path_returns_blocks_and_meta() -> None:
    snapshot = {
        "meta": {
            "prompt_blocks_result": {
                "ok": True,
                "blocks": [
                    {"block_type": "system", "content": "A", "source": "hot_core", "sha256": "x"},
                    {"block_type": "rules", "content": "B", "source": "hot_core", "sha256": "y"},
                    {"block_type": "context", "content": "C", "source": "payload_v3", "sha256": "z"},
                    {"block_type": "rules", "content": "D", "source": "hot_core", "sha256": "w"},
                ],
                "meta": {"category": "scene"},
            }
        }
    }

    out = inspect_prompt_blocks(snapshot=snapshot)

    assert out["ok"] is True
    assert out["blocks"] == snapshot["meta"]["prompt_blocks_result"]["blocks"]
    assert out["meta"]["count"] == len(out["blocks"])
    assert out["meta"]["block_types"] == ["context", "rules", "system"]
    assert out["meta"]["source"] == "snapshot.meta.prompt_blocks_result"


def test_missing_prompt_blocks_graceful_fail() -> None:
    out = inspect_prompt_blocks(snapshot={})

    assert out["ok"] is False
    assert out["error"] == "missing_prompt_blocks"
    assert out["blocks"] == []
    assert out["meta"]["count"] == 0
