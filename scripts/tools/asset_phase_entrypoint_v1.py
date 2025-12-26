from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


DEFAULT_PACK_PATH = Path("knowledge/decomp_template_pack_v1.json")
REQUIRED_TOP_KEYS = {"version", "source", "generated_utc", "packs"}
REQUIRED_PACK_KEYS = {
    "template_id",
    "pack",
    "entry_id",
    "title",
    "prompt_text",
    "pattern_features",
    "writing_moves",
    "guardrails",
    "source_refs",
}


def load_pack(path: str | Path = DEFAULT_PACK_PATH) -> Dict[str, Any]:
    """Load the decomp template pack JSON (read-only)."""
    pack_path = Path(path)
    obj = json.loads(pack_path.read_text(encoding="utf-8"))
    if set(obj.keys()) != REQUIRED_TOP_KEYS:
        raise ValueError(f"invalid top-level keys: {set(obj.keys())}")
    packs = obj.get("packs")
    if not isinstance(packs, dict):
        raise ValueError("invalid packs: must be dict")
    for name, items in packs.items():
        if not isinstance(items, list):
            raise ValueError(f"invalid pack list for {name}")
        for item in items:
            if set(item.keys()) != REQUIRED_PACK_KEYS:
                raise ValueError(f"invalid pack item keys for {name}: {set(item.keys())}")
    return obj


def list_templates(pack_name: str, path: str | Path = DEFAULT_PACK_PATH) -> List[Dict[str, Any]]:
    """List templates for the given pack in stable order as stored."""
    obj = load_pack(path)
    packs = obj["packs"]
    if pack_name not in packs:
        raise KeyError(f"unknown pack: {pack_name}")
    return list(packs[pack_name])
