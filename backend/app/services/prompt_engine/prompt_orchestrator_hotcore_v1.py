from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

HOT_CORE_ROOT = Path("knowledge_hot_core")
HOT_CORE_INDEX_PATH = HOT_CORE_ROOT / "knowledge_index.json"
ALLOWED_CATEGORIES = {"outline", "scene", "revision", "technique", "knowhow"}

ERROR_MISSING_HOT_CORE = "missing_hot_core"
ERROR_INVALID_HOT_CORE_JSON = "invalid_hot_core_json"
ERROR_MISSING_PAYLOAD_V3 = "missing_payload_v3"
ERROR_MISSING_REQUIRED_FIELDS = "missing_required_fields"


def _stable_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def _hash_content(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _error(code: str) -> Dict[str, Any]:
    return {"ok": False, "error": code, "blocks": [], "meta": {}}


def _parse_front_matter(lines: List[str]) -> Dict[str, str]:
    if not lines or lines[0].strip() != "---":
        return {}
    out: Dict[str, str] = {}
    i = 1
    while i < len(lines):
        line = lines[i].strip()
        if line == "---":
            break
        if not line:
            i += 1
            continue
        if line.startswith("- "):
            i += 1
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            out[key.strip()] = val.strip()
        i += 1
    return out


def _parse_md(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    fm = _parse_front_matter(lines)
    title = fm.get("title", "").strip()

    section = ""
    pattern_features: List[str] = []
    writing_moves: List[str] = []
    guardrails: List[str] = []
    source_refs: List[str] = []

    def _add(target: List[str], item: str) -> None:
        item = item.strip()
        if item:
            target.append(item)

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        lower = line.lower()
        if lower.startswith("pattern features") or lower.startswith("pattern_features"):
            section = "pattern_features"
            continue
        if lower.startswith("writing moves") or lower.startswith("writing_moves"):
            section = "writing_moves"
            continue
        if lower.startswith("guardrails"):
            section = "guardrails"
            continue
        if lower.startswith("source refs") or lower.startswith("source_refs"):
            section = "source_refs"
            continue
        if line.startswith("- "):
            item = line[2:].strip()
            if section == "pattern_features":
                if item.startswith("source_ref:"):
                    _add(source_refs, item.split("source_ref:", 1)[1].strip())
                else:
                    _add(pattern_features, item)
            elif section == "writing_moves":
                _add(writing_moves, item)
            elif section == "guardrails":
                _add(guardrails, item)
            elif section == "source_refs":
                _add(source_refs, item)

    return {
        "title": title,
        "pattern_features": pattern_features,
        "writing_moves": writing_moves,
        "guardrails": guardrails,
        "source_refs": source_refs,
    }


def _load_hot_core_entries() -> List[Dict[str, Any]]:
    if not HOT_CORE_INDEX_PATH.is_file():
        raise FileNotFoundError(str(HOT_CORE_INDEX_PATH))
    try:
        index_obj = json.loads(HOT_CORE_INDEX_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("invalid_hot_core_json") from exc

    if not isinstance(index_obj, list):
        raise ValueError("invalid_hot_core_json")

    entries: List[Dict[str, Any]] = []
    for item in sorted(index_obj, key=lambda x: str(x.get("id", "")) if isinstance(x, dict) else ""):
        if not isinstance(item, dict):
            continue
        entry_id = str(item.get("id") or "").strip()
        category = str(item.get("type") or "").strip()
        rel_path = str(item.get("path") or "").strip()
        if not entry_id or not category or not rel_path:
            continue
        md_path = HOT_CORE_ROOT / rel_path
        if not md_path.is_file():
            raise FileNotFoundError(str(md_path))
        md = _parse_md(md_path)
        entries.append(
            {
                "id": entry_id,
                "category": category,
                "title": md.get("title") or entry_id,
                "pattern_features": md.get("pattern_features") or [],
                "writing_moves": md.get("writing_moves") or [],
                "guardrails": md.get("guardrails") or [],
                "source_refs": md.get("source_refs") or [],
            }
        )

    return entries


def _select_category(payload_v3: Dict[str, Any]) -> str:
    scene_type = payload_v3.get("scene_type")
    if isinstance(scene_type, str) and scene_type.strip():
        value = scene_type.strip().lower()
    else:
        value = ""
    if value not in ALLOWED_CATEGORIES:
        return "scene"
    return value


def _render_rules(category: str, entries: List[Dict[str, Any]]) -> str:
    lines: List[str] = [f"HOT_CORE_RULES:{category}", ""]
    for entry in entries:
        lines.append(f"- id: {entry['id']}")
        lines.append(f"  title: {entry['title']}")
        if entry["pattern_features"]:
            lines.append("  pattern_features: " + ", ".join(entry["pattern_features"]))
        if entry["writing_moves"]:
            lines.append("  writing_moves:")
            for move in entry["writing_moves"]:
                lines.append(f"    - {move}")
        if entry["guardrails"]:
            lines.append("  guardrails:")
            for guard in entry["guardrails"]:
                lines.append(f"    - {guard}")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def _render_context(payload_v3: Dict[str, Any]) -> str:
    snapshot = {
        "scene_type": payload_v3.get("scene_type"),
        "template_context": payload_v3.get("template_context") or {},
        "orchestrator_context": payload_v3.get("orchestrator_context") or {},
        "evaluator_context": payload_v3.get("evaluator_context") or {},
    }
    return "PAYLOAD_V3_CONTEXT\n" + _stable_json(snapshot) + "\n"


def _block(block_type: str, content: str, source: str) -> Dict[str, str]:
    return {
        "block_type": block_type,
        "content": content,
        "source": source,
        "sha256": _hash_content(content),
    }


def build_prompt_blocks(*, payload_v3: dict) -> Dict[str, Any]:
    if not isinstance(payload_v3, dict) or not payload_v3:
        return _error(ERROR_MISSING_PAYLOAD_V3)

    try:
        entries = _load_hot_core_entries()
    except FileNotFoundError:
        return _error(ERROR_MISSING_HOT_CORE)
    except ValueError:
        return _error(ERROR_INVALID_HOT_CORE_JSON)

    if not entries:
        return _error(ERROR_MISSING_REQUIRED_FIELDS)

    category = _select_category(payload_v3)
    selected = [e for e in entries if e["category"] == category]
    if not selected and category != "scene":
        selected = [e for e in entries if e["category"] == "scene"]
        category = "scene"

    if not selected:
        return _error(ERROR_MISSING_REQUIRED_FIELDS)

    system_content = "SYSTEM: Prompt Orchestrator HotCore v1 (read-only)\n"
    rules_content = _render_rules(category, selected)
    context_content = _render_context(payload_v3)

    blocks = [
        _block("system", system_content, "hot_core"),
        _block("rules", rules_content, "hot_core"),
        _block("context", context_content, "payload_v3"),
    ]

    meta = {
        "category": category,
        "hot_core_count": len(selected),
        "hot_core_index": str(HOT_CORE_INDEX_PATH),
    }

    return {"ok": True, "blocks": blocks, "meta": meta}
