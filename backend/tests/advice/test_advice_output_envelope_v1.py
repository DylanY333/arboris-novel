from __future__ import annotations

import pytest

from app.services.advice.advice_output_envelope_v1 import build_advice_output_envelope_v1


def test_advice_output_envelope_fields():
    env = build_advice_output_envelope_v1(content="建議內容", author_confirmed=True)
    assert env.type == "advice"
    assert env.scope == "non-writing"
    assert env.author_confirmed is True
    assert env.applies_changes is False


def test_advice_output_envelope_requires_confirmed():
    with pytest.raises(ValueError):
        build_advice_output_envelope_v1(content="x", author_confirmed=False)
