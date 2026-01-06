from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

# Reuse existing NS-UX-200 validator if present.
try:
    from backend.app.validators.ns_ux_200_language_validator_v1 import validate_ns_ux_200_language, LanguageOutput  # type: ignore
except Exception:  # pragma: no cover
    validate_ns_ux_200_language = None
    LanguageOutput = None

@dataclass(frozen=True)
class P4OutputEnvelope:
    channel: str
    text: str
    is_observation_only: bool
    advice_mode: bool
    author_confirmed: bool
    decision_trace: str = ""

class GateViolation(RuntimeError):
    pass

def apply_p4_author_visible_gates_v1(env: P4OutputEnvelope) -> None:
    # Minimal mechanical invariants (no inference).
    if env.advice_mode:
        if not env.author_confirmed:
            raise GateViolation("P4_INVARIANT_FAIL: advice_mode requires author_confirmed")
        if env.is_observation_only:
            raise GateViolation("P4_INVARIANT_FAIL: advice_mode requires is_observation_only=False")
    else:
        if not env.is_observation_only:
            raise GateViolation("P4_INVARIANT_FAIL: non-advice requires is_observation_only=True")

    # NS-UX-200 language boundary enforcement (if available in repo).
    if validate_ns_ux_200_language and LanguageOutput:
        res = validate_ns_ux_200_language(output=LanguageOutput(text=env.text, is_observation_only=env.is_observation_only))
        if not getattr(res, "passed", False):
            raise GateViolation(f"NSUX200_FAIL: {getattr(res, violations, [])}")
