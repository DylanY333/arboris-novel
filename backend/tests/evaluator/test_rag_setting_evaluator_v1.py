from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.evaluator.rag_setting_evaluator_v1 import (
    evaluate_rag_settings,
    get_constants,
)


def test_get_constants_is_deterministic_and_nonempty() -> None:
    c1: Dict[str, float] = get_constants()
    c2: Dict[str, float] = get_constants()

    assert isinstance(c1, dict)
    assert c1, "constants must be non-empty"
    assert c1 == c2, "get_constants() must be deterministic"

    assert set(c1.keys()) == {
        "precision_k",
        "overlap_target",
        "overlap_denominator",
        "freshness_days",
        "stability_divisor",
    }


def test_evaluate_rag_settings_returns_4_float_keys_and_is_deterministic() -> None:
    cfg: Dict[str, Any] = {"any": "value", "n": 1}

    out1: Dict[str, Any] = evaluate_rag_settings(cfg)
    out2: Dict[str, Any] = evaluate_rag_settings(cfg)

    assert set(out1.keys()) == {
        "precision_at_k",
        "context_overlap",
        "index_freshness",
        "stability_score",
    }
    assert out1 == out2, "same input must produce same output (deterministic)"

    for k in out1.keys():
        assert isinstance(out1[k], float), f"{k} must be float"
