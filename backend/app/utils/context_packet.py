from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, MutableSequence, Sequence

MAX_LINES = 800
MAX_VALUE_CHARS = 480


def truncate(text: str, limit: int = MAX_VALUE_CHARS) -> str:
    stripped = (text or "").strip()
    if len(stripped) <= limit:
        return stripped
    return f"{stripped[:limit].rstrip()}..."


def render_toon_packet(sections: Mapping[str, Any]) -> str:
    lines: List[str] = []
    for key, value in sections.items():
        if value in (None, "", [], {}, ()):
            continue
        heading = key.replace("_", " ").title()
        lines.append(f"== {heading}")
        _render_value(value, lines, indent=0)
        if len(lines) >= MAX_LINES:
            break
    return "\n".join(lines[:MAX_LINES])


def _render_value(value: Any, lines: MutableSequence[str], indent: int) -> None:
    if len(lines) >= MAX_LINES:
        return
    prefix = "  " * indent
    if isinstance(value, str):
        lines.append(f"{prefix}- {truncate(value)}")
    elif isinstance(value, Mapping):
        for idx, (key, item) in enumerate(value.items()):
            if item in (None, "", [], {}, ()):
                continue
            label = key.replace("_", " ")
            if isinstance(item, (Mapping, Sequence)) and not isinstance(item, str):
                lines.append(f"{prefix}- {label}:")
                _render_value(item, lines, indent + 1)
            else:
                lines.append(f"{prefix}- {label}: {truncate(str(item))}")
            if len(lines) >= MAX_LINES:
                break
    elif isinstance(value, Sequence):
        for entry in value:
            if isinstance(entry, (Mapping, Sequence)) and not isinstance(entry, str):
                lines.append(f"{prefix}- item:")
                _render_value(entry, lines, indent + 1)
            else:
                lines.append(f"{prefix}- {truncate(str(entry))}")
            if len(lines) >= MAX_LINES:
                break
    else:
        lines.append(f"{prefix}- {truncate(str(value))}")


def compute_token_savings(json_payload: str, toon_payload: str) -> Dict[str, float]:
    json_chars = len(json_payload or "")
    toon_chars = len(toon_payload or "")
    delta = json_chars - toon_chars
    percent = round((delta / json_chars) * 100, 2) if json_chars else 0.0
    return {
        "json_chars": json_chars,
        "toon_chars": toon_chars,
        "delta_chars": delta,
        "delta_percent": percent,
    }
