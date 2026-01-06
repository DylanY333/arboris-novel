from pathlib import Path
import sys

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.validators.p4_author_visible_gate_v1 import (
    P4OutputEnvelope, apply_p4_author_visible_gates_v1, GateViolation
)

def test_invariant_blocks_advice_without_confirm():
    env = P4OutputEnvelope(channel="chat", text="x", is_observation_only=False, advice_mode=True, author_confirmed=False)
    with pytest.raises(GateViolation):
        apply_p4_author_visible_gates_v1(env)

def test_invariant_blocks_non_advice_with_observation_false():
    env = P4OutputEnvelope(channel="chat", text="x", is_observation_only=False, advice_mode=False, author_confirmed=False)
    with pytest.raises(GateViolation):
        apply_p4_author_visible_gates_v1(env)

def test_pass_minimal_observation():
    env = P4OutputEnvelope(channel="chat", text="段落A长度变化。", is_observation_only=True, advice_mode=False, author_confirmed=False)
    apply_p4_author_visible_gates_v1(env)

def test_pass_chat_channel_observation():
    env = P4OutputEnvelope(channel="chat", text="資訊回覆。", is_observation_only=True, advice_mode=False, author_confirmed=False)
    apply_p4_author_visible_gates_v1(env)

def test_pass_explain_channel_observation():
    env = P4OutputEnvelope(channel="explain", text="Explain panel output.", is_observation_only=True, advice_mode=False, author_confirmed=False)
    apply_p4_author_visible_gates_v1(env)

def test_pass_voice_channel_observation():
    env = P4OutputEnvelope(channel="voice", text="語音轉寫內容。", is_observation_only=True, advice_mode=False, author_confirmed=False)
    apply_p4_author_visible_gates_v1(env)
