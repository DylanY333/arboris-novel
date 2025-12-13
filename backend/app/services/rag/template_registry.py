from __future__ import annotations

import copy
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Tuple

ACTIVE = "active"
DEPRECATED = "deprecated"
REGENERATED = "regenerated"

ALLOWED_STATES = {ACTIVE, DEPRECATED, REGENERATED}
_VERSION_RE = re.compile(r"^v([1-9]\d*)$")


@dataclass
class TemplateRecord:
    template_id: str
    version: str
    version_number: int
    state: str
    template: Mapping[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "template_id": self.template_id,
            "version": self.version,
            "version_number": self.version_number,
            "state": self.state,
            "template": copy.deepcopy(self.template),
            "metadata": copy.deepcopy(self.metadata),
        }


class TemplateRegistry:
    """
    Deterministic in-memory registry for template lifecycle and version tracking (NS-RAG-047).
    """

    def __init__(self) -> None:
        self._records: Dict[str, Dict[str, TemplateRecord]] = {}

    def register(
        self,
        template_obj: Mapping[str, Any],
        template_id: str,
        version: str,
        state: str = ACTIVE,
        metadata: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        template_id = self._normalize_template_id(template_id)
        version_number = self._parse_version(version)
        self._validate_state(state)

        template_copy: Dict[str, Any] = copy.deepcopy(dict(template_obj or {}))
        embedded_id = str(template_copy.get("template_id") or template_copy.get("id") or "").strip()
        if embedded_id and embedded_id != template_id:
            raise ValueError("template_id mismatch between argument and template payload")

        if template_id not in self._records:
            if version_number != 1:
                raise ValueError("first version must start at v1")
            self._records[template_id] = {}
        else:
            if version in self._records[template_id]:
                raise ValueError(f"template_id={template_id} version={version} already registered")
            max_version_number = max(rec.version_number for rec in self._records[template_id].values())
            if version_number != max_version_number + 1:
                raise ValueError(f"next version for {template_id} must be v{max_version_number + 1}")

        record_metadata = copy.deepcopy(dict(metadata or {}))
        record = TemplateRecord(
            template_id=template_id,
            version=version,
            version_number=version_number,
            state=state,
            template=template_copy,
            metadata=record_metadata,
        )
        self._records[template_id][version] = record
        if state == ACTIVE:
            self._deprecate_other_actives(template_id, keep_version=version)
        return record.to_dict()

    def get(self, template_id: str, version: str) -> Optional[Dict[str, Any]]:
        record = self._records.get(template_id, {}).get(version)
        return record.to_dict() if record else None

    def get_active(self, template_id: str) -> Optional[Dict[str, Any]]:
        records = self._records.get(template_id)
        if not records:
            return None
        active_records = [rec for rec in records.values() if rec.state == ACTIVE]
        if not active_records:
            return None
        latest = max(active_records, key=lambda rec: rec.version_number)
        return latest.to_dict()

    def list_versions(self, template_id: str, order: str = "latest_first") -> List[Dict[str, Any]]:
        records = list(self._records.get(template_id, {}).values())
        if order not in {"latest_first", "oldest_first"}:
            raise ValueError("order must be 'latest_first' or 'oldest_first'")
        records.sort(key=lambda rec: rec.version_number, reverse=order == "latest_first")
        return [rec.to_dict() for rec in records]

    def deprecate(self, template_id: str, version: str, reason: Optional[str] = None) -> Dict[str, Any]:
        record = self._get_record(template_id, version)
        record.state = DEPRECATED
        if reason:
            record.metadata["deprecate_reason"] = reason
        return record.to_dict()

    def regenerate(
        self,
        template_id: str,
        from_version: str,
        template_obj: Mapping[str, Any],
        triggered_by: str,
        drift_reason: str,
        timestamp: Optional[str] = None,
        promote_to_active: bool = True,
    ) -> Tuple[str, Dict[str, Any]]:
        if timestamp is None:
            raise ValueError("timestamp is required for regeneration auditability")

        source_record = self._get_record(template_id, from_version)
        source_record.state = DEPRECATED

        next_version_number = self._next_version_number(template_id)
        next_version = self._format_version(next_version_number)
        metadata = {
            "supersedes": f"{template_id}:{from_version}",
            "triggered_by": triggered_by,
            "drift_reason": drift_reason,
            "timestamp": timestamp,
        }
        new_state = REGENERATED if not promote_to_active else ACTIVE
        new_record = self.register(
            template_obj=template_obj,
            template_id=template_id,
            version=next_version,
            state=new_state,
            metadata=metadata,
        )
        if promote_to_active and new_record["state"] != ACTIVE:
            new_record = self._set_state(template_id, next_version, ACTIVE)
        return next_version, new_record

    def _next_version_number(self, template_id: str) -> int:
        records = self._records.get(template_id)
        if not records:
            raise ValueError(f"template_id={template_id} has no versions to regenerate")
        return max(rec.version_number for rec in records.values()) + 1

    def _format_version(self, version_number: int) -> str:
        return f"v{version_number}"

    def _deprecate_other_actives(self, template_id: str, keep_version: str) -> None:
        for version, record in self._records.get(template_id, {}).items():
            if version != keep_version and record.state == ACTIVE:
                record.state = DEPRECATED

    def _set_state(self, template_id: str, version: str, state: str) -> Dict[str, Any]:
        self._validate_state(state)
        record = self._get_record(template_id, version)
        record.state = state
        if state == ACTIVE:
            self._deprecate_other_actives(template_id, keep_version=version)
        return record.to_dict()

    def _get_record(self, template_id: str, version: str) -> TemplateRecord:
        record = self._records.get(template_id, {}).get(version)
        if not record:
            raise KeyError(f"{template_id}:{version} not found")
        return record

    def _parse_version(self, version: str) -> int:
        text = (version or "").strip()
        match = _VERSION_RE.match(text)
        if not match:
            raise ValueError("version must match vN where N is a positive integer")
        return int(match.group(1))

    def _normalize_template_id(self, template_id: str) -> str:
        normalized = (template_id or "").strip()
        if not normalized:
            raise ValueError("template_id is required")
        return normalized

    def _validate_state(self, state: str) -> None:
        if state not in ALLOWED_STATES:
            raise ValueError(f"state must be one of {sorted(ALLOWED_STATES)}")
