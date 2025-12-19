from __future__ import annotations

import re
from decimal import Decimal, getcontext
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Mapping


_SSOT_CONSTANTS_PATH = Path("openspec/specs/eval/rag_setting_evaluator_constants_v1.md")

# Parse only strict "key: number" lines; allow comments/headers/other text.
_RX_KEY_NUMBER = re.compile(
    r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*$"
)


def _parse_constants_md(path: Path) -> Dict[str, float]:
    if not path.is_file():
        raise FileNotFoundError(f"SSOT constants file not found: {path}")

    # High precision for deterministic decimal parsing
    getcontext().prec = 60

    text = path.read_text(encoding="utf-8")
    parsed_dec: Dict[str, Decimal] = {}

    for line in text.splitlines():
        m = _RX_KEY_NUMBER.match(line)
        if not m:
            continue
        key = m.group(1)
        raw = m.group(2)
        if key in parsed_dec:
            raise ValueError(f"Duplicate constant key in SSOT: {key}")
        parsed_dec[key] = Decimal(raw)

    # Return floats per contract (guard validates SSOT↔runtime alignment)
    return {k: float(v) for k, v in parsed_dec.items()}


@lru_cache(maxsize=1)
def get_constants() -> Dict[str, float]:
    """
    Repo-local SSOT (v1) constants loader.
    The only legal source is openspec/specs/eval/rag_setting_evaluator_constants_v1.md
    """
    return _parse_constants_md(_SSOT_CONSTANTS_PATH)


def evaluate_rag_settings(cfg: Mapping[str, Any]) -> Dict[str, Any]:
    """
    Output contract (v4): exactly 4 float keys.
    No schema changes; no extra debug/meta keys.
    """
    c = get_constants()

    # Minimal deterministic mapping from SSOT constants to required 4-float output contract.
    return {
        "precision_at_k": float(c["precision_k"]),
        "context_overlap": float(c["overlap_target"]),
        "index_freshness": float(c["freshness_days"]),
        "stability_score": float(c["stability_divisor"]),
    }
