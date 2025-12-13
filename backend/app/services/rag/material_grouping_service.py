from __future__ import annotations

from typing import Any, Dict, Mapping, Sequence

# Canonical group ordering per NS-RAG-018; do not reorder.
CANONICAL_GROUP_ORDER = [
    "template_context",
    "character_context",
    "worldbook_context",
    "prior_events",
    "constraints",
]


def group_materials(raw_materials: Any) -> Dict[str, Any]:
    """
    Deterministic transform: package Orchestrator v3 outputs into canonical Material Package groups.
    """
    payload = _material_payload(raw_materials)
    orchestrator_context = _extract(payload, "orchestrator_context") or _extract(raw_materials, "orchestrator_context")
    warning_emitter = _WarningEmitter(orchestrator_context)

    template_context = _collect_template_context(payload, orchestrator_context)
    character_context = _pass_through_or_empty(_extract(payload, "character_context"))
    worldbook_context = _pass_through_or_empty(_extract(payload, "worldbook_context"))
    prior_events = _collect_prior_events(_extract(payload, "prior_events"), warning_emitter)
    constraints = _pass_through_sequence(_extract(payload, "constraints"))

    _record_unknown(payload, orchestrator_context, warning_emitter)

    return {
        "template_context": template_context,
        "character_context": character_context,
        "worldbook_context": worldbook_context,
        "prior_events": prior_events,
        "constraints": constraints,
    }


def _material_payload(raw_materials: Any) -> Any:
    if raw_materials is None:
        return {}
    if isinstance(raw_materials, Mapping):
        return raw_materials.get("payload_v3") or raw_materials
    if hasattr(raw_materials, "payload_v3"):
        nested = getattr(raw_materials, "payload_v3")
        return nested if nested is not None else raw_materials
    return raw_materials


def _extract(source: Any, key: str) -> Any:
    if source is None:
        return None
    if isinstance(source, Mapping):
        return source.get(key)
    return getattr(source, key, None)


def _ensure_sequence(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return list(value)
    return [value]


def _pass_through_or_empty(value: Any) -> Any:
    return value if value is not None else []


def _pass_through_sequence(value: Any) -> list[Any]:
    return _ensure_sequence(value)


def _collect_template_context(payload: Any, orchestrator_context: Any) -> list[Any]:
    templates: list[Any] = []
    template_context = _extract(payload, "template_context")
    if template_context is not None:
        templates.extend(_ensure_sequence(template_context))

    response_templates = _extract(payload, "template_candidates")
    if response_templates:
        templates.extend(_ensure_sequence(response_templates))

    orchestrator_templates = _extract(orchestrator_context, "template_candidates")
    if orchestrator_templates:
        templates.extend(_ensure_sequence(orchestrator_templates))

    return templates


def _collect_prior_events(prior_events: Any, warning_emitter: "_WarningEmitter") -> list[Any]:
    events = _ensure_sequence(prior_events)
    filtered: list[Any] = []
    for index, event in enumerate(events):
        event_id = _field_value(event, "event_id")
        if event_id is None or (isinstance(event_id, str) and not event_id.strip()):
            warning_emitter.emit(
                code="missing_event_id",
                message="prior_event dropped due to missing event_id",
                group_key="prior_events",
                item_id=_item_id(event, fallback=f"prior_events:{index}", allow_scene_id=False),
            )
            continue
        filtered.append(event)
    return filtered


def _record_unknown(payload: Any, orchestrator_context: Any, warning_emitter: "_WarningEmitter") -> None:
    groups_value = _extract(payload, "groups")
    if groups_value is None:
        groups_value = _extract(orchestrator_context, "groups")

    unknown_items: list[tuple[str, Any, int]] = []
    for index, group in enumerate(_ensure_sequence(groups_value)):
        unknown_items.append(("groups", group, index))

    if isinstance(payload, Mapping):
        candidate_entries = payload.items()
    else:
        payload_dict = getattr(payload, "__dict__", None) or {}
        candidate_entries = payload_dict.items()

    for key, value in candidate_entries:
        if key.startswith("_"):
            continue
        if key == "orchestrator_context":
            continue
        if key.endswith("_context") and key not in CANONICAL_GROUP_ORDER:
            for index, item in enumerate(_ensure_sequence(value)):
                unknown_items.append((key, item, index))

    for group_name, item, index in unknown_items:
        warning_emitter.emit(
            code="unknown_material",
            message="unknown material dropped",
            group_key=group_name,
            item_id=_item_id(item, fallback=f"{group_name}:{index}"),
        )


def _field_value(item: Any, key: str) -> Any:
    if isinstance(item, Mapping):
        return item.get(key)
    return getattr(item, key, None)


def _item_id(item: Any, *, fallback: str, allow_scene_id: bool = True) -> str:
    keys = ["event_id", "id", "label", "template_id"]
    if allow_scene_id:
        keys.insert(1, "scene_id")

    for key in keys:
        value = _field_value(item, key)
        if value:
            return str(value)
    return fallback


class _WarningEmitter:
    def __init__(self, orchestrator_context: Any):
        self._orchestrator_context = orchestrator_context

    def emit(self, *, code: str, message: str, group_key: str, item_id: str) -> None:
        ctx = self._orchestrator_context
        if ctx is None:
            raise RuntimeError("warnings carrier unavailable on orchestrator_context")

        warnings = _extract(ctx, "warnings")
        if warnings is None:
            warnings = []
            _set_attr(ctx, "warnings", warnings)

        warning: Dict[str, Any] = {
            "code": code,
            "message": message,
            "group_key": group_key,
            "item_id": item_id,
        }
        warnings.append(warning)


def _set_attr(target: Any, key: str, value: Any) -> None:
    if isinstance(target, Mapping):
        target[key] = value
    else:
        setattr(target, key, value)


__all__ = ["group_materials", "CANONICAL_GROUP_ORDER"]
