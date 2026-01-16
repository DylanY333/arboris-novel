from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AdviceOutputEnvelope:
    type: str
    scope: str
    author_confirmed: bool
    applies_changes: bool
    content: str


def build_advice_output_envelope_v1(*, content: str, author_confirmed: bool) -> AdviceOutputEnvelope:
    if not author_confirmed:
        raise ValueError("author_confirmed must be true for advice envelope")
    return AdviceOutputEnvelope(
        type="advice",
        scope="non-writing",
        author_confirmed=True,
        applies_changes=False,
        content=content,
    )


__all__ = ["AdviceOutputEnvelope", "build_advice_output_envelope_v1"]
