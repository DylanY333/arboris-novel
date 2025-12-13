from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from ...schemas.worldbook import WorldbookEntityBase

AllowedInput = Union[str, Dict[str, Any], List[Any]]

_NORMALIZATION_PIPELINE_VERSION = "wb-norm-v1"
_NORMALIZATION_TIMESTAMP = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

_DOMAIN_TYPE_MAP: Dict[str, Tuple[str, str]] = {
    "weapon": ("item", "item:weapon"),
    "building": ("location", "role:stronghold"),
    "culture": ("faction", "faction:culture"),
    "society": ("faction", "faction:society"),
    "religion": ("faction", "faction:religion"),
    "faction": ("faction", "faction:organization"),
    "magic": ("concept", "role:magic-system"),
    "history": ("concept", "role:history"),
    "concept": ("concept", "role:concept"),
}

_TYPE_KEYWORDS: Dict[str, Sequence[str]] = {
    "weapon": ("weapon", "blade", "sword", "bow", "rifle", "gun", "cannon", "spear", "axe"),
    "building": ("fort", "fortress", "temple", "citadel", "tower", "castle", "city", "keep", "harbor"),
    "culture": ("culture", "tradition", "custom", "heritage"),
    "society": ("society", "tribe", "clan", "community", "order"),
    "religion": ("faith", "religion", "church", "cult", "worship", "rite"),
    "faction": ("faction", "guild", "league", "cabal", "kingdom", "empire"),
    "magic": ("magic", "arcane", "sorcery", "mana", "ritual", "spell"),
    "history": ("history", "chronicle", "annals"),
    "concept": ("concept", "principle", "law", "philosophy"),
}

_LOCALE_KEYWORDS: Dict[str, Sequence[str]] = {
    "locale:arctic": ("arctic", "tundra", "frost", "snow", "glacier"),
    "locale:desert": ("desert", "dune", "sand"),
    "locale:mountain": ("mountain", "peak", "ridge"),
    "locale:forest": ("forest", "jungle", "grove"),
    "locale:coastal": ("harbor", "port", "bay", "coast", "sea", "ocean"),
    "locale:urban": ("city", "metropolis"),
}

_ERA_KEYWORDS: Dict[str, Sequence[str]] = {
    "ancient": ("ancient", "old", "antique"),
    "modern": ("modern", "contemporary"),
    "futuristic": ("futuristic", "advanced"),
    "medieval": ("medieval", "feudal"),
}

_RELATION_PATTERNS: Sequence[Tuple[str, str, str]] = (
    (r"\bheld by the ([A-Z][\w\s'-]+)", "belongs_to", "uni"),
    (r"\bcontrolled by the ([A-Z][\w\s'-]+)", "belongs_to", "uni"),
    (r"\bfor the ([A-Z][\w\s'-]+) order", "belongs_to", "uni"),
    (r"\bopposes the ([A-Z][\w\s'-]+)", "enemy_of", "bi"),
    (r"\bopposing the ([A-Z][\w\s'-]+)", "enemy_of", "bi"),
    (r"\brivals?\s+the ([A-Z][\w\s'-]+)", "enemy_of", "bi"),
    (r"\ballied with the ([A-Z][\w\s'-]+)", "allied_with", "bi"),
    (r"\bin the (city|town|region|realm|harbor|citadel|keep)\s+of\s+([A-Z][\w\s'-]+)", "located_in", "uni"),
    (r"\bbased in ([A-Z][\w\s'-]+)", "located_in", "uni"),
)

_ALLOWED_TAG_PREFIXES = {"role", "locale", "faction", "item", "tone"}
_ALLOWED_RELATION_TYPES = {
    "belongs_to",
    "located_in",
    "part_of",
    "enemy_of",
    "allied_with",
    "descendant_of",
    "ancestor_of",
    "created_by",
    "ideology_of",
}
_RELATION_SYNONYMS = {
    "member-of": "belongs_to",
    "hostile-to": "enemy_of",
    "alliance": "allied_with",
    "ancestral-to": "ancestor_of",
}
_ALLOWED_CE_KEYS = {"hook", "conflict", "timeline", "authority", "pacing", "stakes"}


def normalize(raw_input: AllowedInput) -> List[WorldbookEntityBase]:
    """
    Normalize raw world knowledge (text/markdown/json) into WorldbookEntity v2 payloads.
    The function is schema-preserving: it only populates fields already defined on WorldbookEntityBase,
    and stores ce_signals/relations inside the `data` envelope to stay within existing structures.
    """
    candidates = _parse_candidates(raw_input)
    normalization_source = _infer_source_type(raw_input)
    entities: List[WorldbookEntityBase] = []
    seen: set[str] = set()

    for candidate in candidates:
        body = _canonicalize_text(candidate.get("text") or "")
        name = _canonicalize_label(candidate.get("name") or _derive_name_from_text(body))
        if not name:
            continue
        domain_type = _classify_domain_type(candidate.get("type"), name, body)
        if not domain_type or domain_type not in _DOMAIN_TYPE_MAP:
            continue
        entity_type, base_tag = _DOMAIN_TYPE_MAP[domain_type]
        dedupe_key = f"{entity_type}:{name.lower()}"
        if dedupe_key in seen:
            continue

        tags = _derive_tags(base_tag, body, candidate.get("tags"))
        ce_signals = _derive_ce_signals(domain_type, name, body, tags)
        if not tags and not ce_signals:
            continue
        relations = _derive_relations(entity_type, body, candidate.get("relations"))
        source_refs = _derive_source_refs(candidate, normalization_source)

        data_block = _build_data_block(
            aliases=candidate.get("aliases"),
            ce_signals=ce_signals,
            relations=relations,
            source_refs=source_refs,
        )

        entity = WorldbookEntityBase(
            entity_type=entity_type,
            name=name,
            slug=_slugify(name),
            summary=_summarize(body, candidate.get("summary")),
            data=data_block,
            tags=tags or None,
            source=candidate.get("source"),
            project_id=candidate.get("project_id"),
        )
        entities.append(entity)
        seen.add(dedupe_key)

    return entities


def _parse_candidates(raw_input: AllowedInput) -> List[Dict[str, Any]]:
    if isinstance(raw_input, str):
        stripped = raw_input.strip()
        if not stripped:
            return []
        parsed_json = _try_parse_json(stripped)
        if parsed_json is not None:
            return parsed_json
        return _parse_text_candidates(stripped)

    if isinstance(raw_input, dict):
        if "entities" in raw_input and isinstance(raw_input["entities"], list):
            return _normalize_json_entities(raw_input["entities"], raw_input)
        return [_normalize_json_entity(raw_input)]

    if isinstance(raw_input, list):
        return _normalize_json_entities(raw_input)

    return []


def _infer_source_type(raw_input: AllowedInput) -> str:
    if isinstance(raw_input, str):
        return "file"
    if isinstance(raw_input, dict) and raw_input.get("pack_id"):
        return "pack"
    return "manual_edit"


def _try_parse_json(text: str) -> Optional[List[Dict[str, Any]]]:
    if not text.startswith(("{", "[")):
        return None
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return None
    return _parse_candidates(payload)


def _parse_text_candidates(text: str) -> List[Dict[str, Any]]:
    sections = _split_markdown_sections(text)
    if not sections:
        return [
            {
                "name": _derive_name_from_text(text),
                "text": text,
            }
        ]
    return [{"name": title, "text": body} for title, body in sections]


def _split_markdown_sections(text: str) -> List[Tuple[str, str]]:
    header_pattern = re.compile(r"^(#{1,6})\s*(.+)$")
    sections: List[Tuple[str, str]] = []
    current_title: Optional[str] = None
    current_lines: List[str] = []

    for line in text.splitlines():
        header_match = header_pattern.match(line.strip())
        if header_match:
            if current_title or current_lines:
                sections.append((current_title or _derive_name_from_text("\n".join(current_lines)), "\n".join(current_lines).strip()))
            current_title = header_match.group(2).strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_title or current_lines:
        sections.append((current_title or _derive_name_from_text("\n".join(current_lines)), "\n".join(current_lines).strip()))
    return sections


def _normalize_json_entities(entities: Iterable[Any], parent: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for raw in entities:
        if isinstance(raw, dict):
            results.append(_normalize_json_entity(raw, parent))
    return results


def _normalize_json_entity(raw: Dict[str, Any], parent: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    base_tags: List[str] = []
    if isinstance(parent, dict):
        base_tags = [str(tag) for tag in parent.get("tags") or [] if tag]
    return {
        "name": raw.get("name") or raw.get("title") or raw.get("display_name"),
        "text": raw.get("summary") or raw.get("description") or raw.get("text") or "",
        "type": raw.get("type") or raw.get("entity_type"),
        "tags": (raw.get("tags") or []) + base_tags,
        "relations": raw.get("relations") or [],
        "aliases": raw.get("aliases") or [],
        "source": raw.get("source") or (parent.get("source") if isinstance(parent, dict) else None),
        "project_id": raw.get("project_id") or (parent.get("project_id") if isinstance(parent, dict) else None),
    }


def _canonicalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _canonicalize_label(text: str) -> str:
    return _canonicalize_text(text)[:120]


def _derive_name_from_text(text: str) -> str:
    stripped = text.strip()
    if not stripped:
        return ""
    first_line = stripped.splitlines()[0]
    sentence_end = re.split(r"[.!?]", first_line, maxsplit=1)[0]
    candidate = sentence_end.strip() or first_line.strip()
    return candidate[:80]


def _classify_domain_type(declared: Optional[str], name: str, text: str) -> Optional[str]:
    normalized_declared = (declared or "").strip().lower()
    if normalized_declared in _DOMAIN_TYPE_MAP:
        return normalized_declared

    text_blob = f"{name} {text}".lower()
    for candidate, keywords in _TYPE_KEYWORDS.items():
        if any(token in text_blob for token in keywords):
            return candidate
    return None


def _derive_tags(base_tag: str, text: str, provided: Optional[Iterable[Any]]) -> List[str]:
    tags: List[str] = [base_tag] if _is_allowed_tag(base_tag) else []
    for tag in provided or []:
        clean = str(tag).strip()
        if clean and _is_allowed_tag(clean):
            tags.append(clean)

    for tag in _match_keywords(text, _LOCALE_KEYWORDS):
        if _is_allowed_tag(tag):
            tags.append(tag)

    faction_tags = _extract_faction_tags(text)
    for tag in faction_tags:
        if tag not in tags and _is_allowed_tag(tag):
            tags.append(tag)

    return sorted(dict.fromkeys(tag for tag in tags if tag))


def _match_keywords(text: str, mapping: Dict[str, Sequence[str]]) -> List[str]:
    lowered = text.lower()
    results: List[str] = []
    for tag, keywords in mapping.items():
        if any(keyword in lowered for keyword in keywords):
            results.append(tag)
    return results


def _is_allowed_tag(tag: str) -> bool:
    if ":" not in tag:
        return False
    prefix = tag.split(":", 1)[0]
    return prefix in _ALLOWED_TAG_PREFIXES


def _extract_faction_tags(text: str) -> List[str]:
    faction_pattern = re.compile(r"\b([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*)\s+(order|clan|cult|guild|empire|kingdom|cabal|faction|society)")
    results: List[str] = []
    for match in faction_pattern.finditer(text):
        faction_name = match.group(1).strip()
        if faction_name:
            results.append(f"faction:{_slugify(faction_name)}")
    return results


def _derive_ce_signals(domain_type: str, name: str, text: str, tags: Sequence[str]) -> Dict[str, Any]:
    signals: Dict[str, Any] = {}
    hook = _build_hook(name, text)
    if hook:
        signals["hook"] = hook

    conflict = _extract_conflict(text)
    if conflict:
        signals["conflict"] = conflict

    timeline = _extract_timeline(text)
    if timeline:
        signals["timeline"] = timeline

    if domain_type in {"religion", "faction", "society", "culture"}:
        signals["authority"] = "institutional"

    return {key: value for key, value in signals.items() if key in _ALLOWED_CE_KEYS and value}


def _build_hook(name: str, text: str) -> str:
    if text:
        snippet = text.strip().splitlines()[0].strip()
    else:
        snippet = name
    return snippet[:240]


def _extract_conflict(text: str) -> Optional[str]:
    lowered = text.lower()
    conflict_markers = ("conflict", "siege", "war", "rival", "oppose", "opposing", "rebellion", "hostile")
    if any(marker in lowered for marker in conflict_markers):
        return text[:240]
    return None


def _extract_timeline(text: str) -> Optional[str]:
    lowered = text.lower()
    for era, keywords in _ERA_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return era
    return None


def _derive_relations(entity_type: str, text: str, provided: Optional[Iterable[Any]]) -> List[Dict[str, Any]]:
    relations: List[Dict[str, Any]] = []
    for rel in provided or []:
        sanitized = _sanitize_relation(rel)
        if sanitized:
            relations.append(sanitized)

    for pattern, relation_type, directionality in _RELATION_PATTERNS:
        match = re.search(pattern, text)
        if not match:
            continue
        target_name = match.group(2) if len(match.groups()) > 1 else match.group(1)
        if not target_name:
            continue
        candidate = {
            "relation_type": relation_type,
            "target_name": target_name.strip(),
            "target_id": _slugify(target_name),
            "directionality": "bidirectional" if directionality == "bi" else "uni",
            "source_refs": [{"reason": "text-derivation"}],
        }
        if candidate not in relations and _is_relation_allowed(entity_type, relation_type):
            relations.append(candidate)

    return relations


def _sanitize_relation(relation: Any) -> Optional[Dict[str, Any]]:
    if not isinstance(relation, dict):
        return None
    allowed_keys = {"relation_type", "target_id", "target_name", "directionality", "strength", "source_refs"}
    cleaned: Dict[str, Any] = {}
    for key in allowed_keys:
        if key in relation and relation[key] is not None:
            cleaned[key] = relation[key]
    rel_type = cleaned.get("relation_type") or relation.get("type")
    if rel_type:
        mapped_type = _RELATION_SYNONYMS.get(str(rel_type), str(rel_type))
        cleaned["relation_type"] = mapped_type
    target_name = cleaned.get("target_name") or relation.get("target")
    if target_name and "target_name" not in cleaned:
        cleaned["target_name"] = str(target_name)
    if "target_id" not in cleaned and cleaned.get("target_name"):
        cleaned["target_id"] = _slugify(cleaned["target_name"])
    rel_type_value = cleaned.get("relation_type")
    if not rel_type_value or not cleaned.get("target_id"):
        return None
    if rel_type_value not in _ALLOWED_RELATION_TYPES:
        return None
    cleaned.setdefault("directionality", "uni")
    return cleaned


def _is_relation_allowed(source_entity_type: str, relation_type: str) -> bool:
    if relation_type not in _ALLOWED_RELATION_TYPES:
        return False
    if relation_type in {"enemy_of", "allied_with"}:
        return source_entity_type == "faction"
    if relation_type == "ideology_of":
        return source_entity_type == "concept"
    if relation_type == "created_by":
        return source_entity_type == "item"
    if relation_type in {"belongs_to", "part_of"}:
        return source_entity_type in {"item", "location", "faction"}
    if relation_type == "located_in":
        return source_entity_type in {"item", "location", "faction"}
    if relation_type in {"descendant_of", "ancestor_of"}:
        return source_entity_type == "concept"
    return False


def _derive_source_refs(candidate: Dict[str, Any], normalization_source: str) -> List[Dict[str, Any]]:
    refs: List[Dict[str, Any]] = []
    if candidate.get("source"):
        refs.append({"source": candidate["source"]})
    excerpt = _canonicalize_text(candidate.get("text") or "")[:200]
    if excerpt:
        refs.append({"excerpt": excerpt})
    refs.append(
        {
            "normalization_source": normalization_source,
            "source_type": normalization_source,
            "normalization_pipeline_version": _NORMALIZATION_PIPELINE_VERSION,
            "ingest_timestamp": _NORMALIZATION_TIMESTAMP,
        }
    )
    return refs


def _build_data_block(
    *,
    aliases: Optional[Iterable[Any]],
    ce_signals: Dict[str, Any],
    relations: List[Dict[str, Any]],
    source_refs: List[Dict[str, Any]],
) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "aliases": [str(alias) for alias in aliases or [] if alias],
        "ce_signals": ce_signals or {},
        "relations": relations or [],
    }
    if source_refs:
        payload["source_refs"] = source_refs
    if not payload["ce_signals"]:
        payload["pending_review"] = True
    return payload


def _summarize(body: str, fallback: Optional[str]) -> Optional[str]:
    summary_source = (fallback or "").strip() or body.strip()
    return summary_source[:280] if summary_source else None


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug or "entity"


__all__ = ["normalize"]
