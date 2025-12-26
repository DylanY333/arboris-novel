from __future__ import annotations

from typing import Any, Dict, List


ERROR_MISSING_PROMPT_BLOCKS = "missing_prompt_blocks"


def inspect_prompt_blocks(*, snapshot: dict) -> dict:
    if not isinstance(snapshot, dict):
        return {
            "ok": False,
            "error": ERROR_MISSING_PROMPT_BLOCKS,
            "blocks": [],
            "meta": {"count": 0},
        }

    meta = snapshot.get("meta") if isinstance(snapshot.get("meta"), dict) else None
    prompt_blocks_result = meta.get("prompt_blocks_result") if meta else None
    if not isinstance(prompt_blocks_result, dict):
        return {
            "ok": False,
            "error": ERROR_MISSING_PROMPT_BLOCKS,
            "blocks": [],
            "meta": {"count": 0},
        }

    blocks = prompt_blocks_result.get("blocks")
    if not isinstance(blocks, list):
        return {
            "ok": False,
            "error": ERROR_MISSING_PROMPT_BLOCKS,
            "blocks": [],
            "meta": {"count": 0},
        }

    block_types = sorted({b.get("block_type") for b in blocks if isinstance(b, dict) and b.get("block_type")})

    return {
        "ok": True,
        "blocks": blocks,
        "meta": {
            "count": len(blocks),
            "block_types": block_types,
            "source": "snapshot.meta.prompt_blocks_result",
        },
    }
