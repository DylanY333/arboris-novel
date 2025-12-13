from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Optional, Tuple

DRAFT = "draft"
ACTIVE = "active"
DEPRECATED = "deprecated"
REGENERATED = "regenerated"
_VERSION_RE = re.compile(r"^(\d+)\.(\d+)$")


class TemplateLifecycleEngine:
    """
    Deterministic lifecycle engine enforcing NS-RAG-047 Delta3 without external persistence.
    """

    def __init__(self, clock: Optional[Callable[[], Any]] = None) -> None:
        self._clock = clock or (lambda: datetime.now(timezone.utc))
        self._state: Dict[str, Dict[str, str]] = {}

    @staticmethod
    def parse_version(version: str) -> Tuple[int, int]:
        text = (version or "").strip()
        match = _VERSION_RE.match(text)
        if not match:
            raise ValueError("version must be MAJOR.MINOR with numeric components")
        major, minor = int(match.group(1)), int(match.group(2))
        return major, minor

    @classmethod
    def compare_version(cls, a: str, b: str) -> int:
        major_a, minor_a = cls.parse_version(a)
        major_b, minor_b = cls.parse_version(b)
        if major_a != major_b:
            return -1 if major_a < major_b else 1
        if minor_a != minor_b:
            return -1 if minor_a < minor_b else 1
        return 0

    @classmethod
    def next_version(cls, current: str) -> str:
        major, minor = cls.parse_version(current)
        return f"{major}.{minor + 1}"

    def activate(self, template_id: str, version: str) -> Dict[str, str]:
        self.parse_version(version)
        current_state = self._get_state(template_id, version, default=DRAFT)
        if current_state not in {DRAFT, REGENERATED}:
            raise ValueError(f"invalid transition: {current_state} -> {ACTIVE}")
        self._set_state(template_id, version, ACTIVE)
        return self._trace(
            template_id=template_id,
            from_version=version,
            to_version=version,
            from_state=current_state,
            to_state=ACTIVE,
            action="activate",
            reason=None,
        )

    def deprecate(self, template_id: str, version: str, reason: Optional[str]) -> Dict[str, str]:
        self.parse_version(version)
        current_state = self._get_state(template_id, version)
        if current_state != ACTIVE:
            raise ValueError(f"invalid transition: {current_state} -> {DEPRECATED}")
        self._set_state(template_id, version, DEPRECATED)
        return self._trace(
            template_id=template_id,
            from_version=version,
            to_version=version,
            from_state=ACTIVE,
            to_state=DEPRECATED,
            action="deprecate",
            reason=reason,
        )

    def regenerate(self, template_id: str, from_version: str, reason: Optional[str]) -> Tuple[str, Dict[str, str]]:
        self.parse_version(from_version)
        current_state = self._get_state(template_id, from_version)
        if current_state != DEPRECATED:
            raise ValueError(f"invalid transition: {current_state} -> {REGENERATED}")

        new_version = self.next_version(from_version)
        self.parse_version(new_version)
        if self._get_state(template_id, new_version, default=None) is not None:
            raise ValueError(f"version already exists: {template_id}:{new_version}")

        self._set_state(template_id, new_version, REGENERATED)
        self._set_state(template_id, new_version, ACTIVE)
        trace = self._trace(
            template_id=template_id,
            from_version=from_version,
            to_version=new_version,
            from_state=DEPRECATED,
            to_state=ACTIVE,
            action="regenerate",
            reason=reason,
        )
        return new_version, trace

    def _set_state(self, template_id: str, version: str, state: str) -> None:
        if state not in {DRAFT, ACTIVE, DEPRECATED, REGENERATED}:
            raise ValueError(f"unsupported state: {state}")
        self._state.setdefault(template_id, {})[version] = state

    def _get_state(self, template_id: str, version: str, default: Optional[str] = None) -> Optional[str]:
        return self._state.get(template_id, {}).get(version, default)

    def _timestamp(self) -> str:
        ts = self._clock()
        if isinstance(ts, datetime):
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            return ts.isoformat().replace("+00:00", "Z")
        return str(ts)

    def _trace(
        self,
        *,
        template_id: str,
        from_version: Optional[str],
        to_version: Optional[str],
        from_state: Optional[str],
        to_state: Optional[str],
        action: str,
        reason: Optional[str],
    ) -> Dict[str, Optional[str]]:
        return {
            "template_id": template_id,
            "from_version": from_version,
            "to_version": to_version,
            "from_state": from_state,
            "to_state": to_state,
            "action": action,
            "reason": reason,
            "timestamp": self._timestamp(),
        }


__all__ = [
    "TemplateLifecycleEngine",
]
