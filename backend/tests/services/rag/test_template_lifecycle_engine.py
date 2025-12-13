from __future__ import annotations

from datetime import datetime, timezone

import pytest

from app.services.rag.template_lifecycle_engine import (
    ACTIVE,
    DEPRECATED,
    DRAFT,
    REGENERATED,
    TemplateLifecycleEngine,
)


def _fixed_clock_str() -> str:
    return "2025-01-01T00:00:00Z"


def _fixed_clock_dt() -> datetime:
    return datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    "text,expected",
    [
        ("1.0", (1, 0)),
    ],
)
def test_parse_version_valid(text, expected):
    assert TemplateLifecycleEngine.parse_version(text) == expected


@pytest.mark.parametrize("text", ["v1", "1", "1.0.0", "1.a", ""])
def test_parse_version_invalid(text):
    with pytest.raises(ValueError):
        TemplateLifecycleEngine.parse_version(text)


def test_compare_version_numeric():
    assert TemplateLifecycleEngine.compare_version("2.0", "1.9") == 1
    assert TemplateLifecycleEngine.compare_version("1.9", "2.0") == -1
    assert TemplateLifecycleEngine.compare_version("1.10", "1.2") == 1
    assert TemplateLifecycleEngine.compare_version("1.2", "1.10") == -1
    assert TemplateLifecycleEngine.compare_version("3.0", "3.0") == 0


def test_next_version_minor_bump():
    assert TemplateLifecycleEngine.next_version("3.4") == "3.5"


def test_allowed_transition_chain():
    engine = TemplateLifecycleEngine(clock=_fixed_clock_str)
    trace_activate = engine.activate("tpl-1", "1.0")
    assert engine._get_state("tpl-1", "1.0") == ACTIVE
    assert trace_activate["from_state"] == DRAFT
    assert trace_activate["to_state"] == ACTIVE
    assert trace_activate["timestamp"] == "2025-01-01T00:00:00Z"

    trace_deprecate = engine.deprecate("tpl-1", "1.0", reason="quality_drop")
    assert engine._get_state("tpl-1", "1.0") == DEPRECATED
    assert trace_deprecate["from_state"] == ACTIVE
    assert trace_deprecate["to_state"] == DEPRECATED
    assert trace_deprecate["reason"] == "quality_drop"

    new_version, trace_regen = engine.regenerate("tpl-1", from_version="1.0", reason="manual")
    assert new_version == "1.1"
    assert engine._get_state("tpl-1", "1.1") == ACTIVE
    assert trace_regen == {
        "template_id": "tpl-1",
        "from_version": "1.0",
        "to_version": "1.1",
        "from_state": DEPRECATED,
        "to_state": ACTIVE,
        "action": "regenerate",
        "reason": "manual",
        "timestamp": "2025-01-01T00:00:00Z",
    }


def test_forbidden_transitions_raise():
    engine = TemplateLifecycleEngine(clock=_fixed_clock_dt)
    engine.activate("tpl-2", "2.0")

    with pytest.raises(ValueError):
        engine.activate("tpl-2", "2.0")  # active -> active not allowed

    with pytest.raises(ValueError):
        engine.regenerate("tpl-2", from_version="2.0", reason="manual")  # active -> regenerated forbidden

    with pytest.raises(ValueError):
        engine.deprecate("tpl-2", "2.1", reason=None)  # missing version defaults to draft -> deprecated forbidden

    engine.deprecate("tpl-2", "2.0", reason="quality_drop")
    with pytest.raises(ValueError):
        engine.activate("tpl-2", "2.0")  # deprecated -> active forbidden without regen


def test_activate_rejects_invalid_version():
    engine = TemplateLifecycleEngine()
    with pytest.raises(ValueError):
        engine.activate("tpl-err", "v1")
    assert engine._state.get("tpl-err") is None


def test_deprecate_rejects_invalid_version():
    engine = TemplateLifecycleEngine()
    engine._set_state("tpl-err2", "1.0", ACTIVE)
    with pytest.raises(ValueError):
        engine.deprecate("tpl-err2", "1.0.0", reason=None)
    assert engine._state["tpl-err2"]["1.0"] == ACTIVE


def test_clock_injection_and_state_domain():
    engine = TemplateLifecycleEngine(clock=_fixed_clock_str)
    trace = engine.activate("tpl-3", "1.0")
    assert trace["timestamp"] == "2025-01-01T00:00:00Z"
    assert set(engine._state["tpl-3"].values()) <= {DRAFT, ACTIVE, DEPRECATED, REGENERATED}
