from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


HOT_CORE_DIR = Path("knowledge_hot_core")
OUT_PATH = Path("knowledge/decomp_template_pack_v1.json")
INDEX_PATH = HOT_CORE_DIR / "knowledge_index.json"

PACKS = ("structure", "conflict", "character")
PACK_LIMIT = 8

# Fixed ASCII-only header (E4)
HEADER_BY_PACK: Dict[str, str] = {
    "structure": "DECOMP TEMPLATE (structure): Extract structure highlights.\n",
    "conflict": "DECOMP TEMPLATE (conflict): Extract conflict models.\n",
    "character": "DECOMP TEMPLATE (character): Extract character mechanisms.\n",
}


@dataclass(frozen=True)
class Entry:
    id: str
    category: str
    title: str
    writing_moves: List[str]
    pattern_features: List[str]
    guardrails: List[str]
    source_refs: List[str]


def _stable_list(v: Any) -> List[str]:
    if v is None:
        return []
    if isinstance(v, list):
        out = [str(x) for x in v]
        return sorted(out)
    # tolerate single string
    return [str(v)]


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _parse_front_matter(lines: List[str]) -> Dict[str, Any]:
    if not lines or lines[0].strip() != "---":
        return {}
    fm: Dict[str, Any] = {}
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
            key = key.strip()
            val = val.strip()
            if val:
                fm[key] = val
            else:
                fm[key] = []
        i += 1
    return fm


def _parse_md(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    fm = _parse_front_matter(lines)
    title = str(fm.get("title") or "").strip()

    section = ""
    pattern_features: List[str] = []
    writing_moves: List[str] = []
    guardrails: List[str] = []
    source_refs: List[str] = []

    def _add_item(target: List[str], item: str) -> None:
        item = item.strip()
        if not item:
            return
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
                    source_refs.append(item.split("source_ref:", 1)[1].strip())
                else:
                    _add_item(pattern_features, item)
            elif section == "writing_moves":
                _add_item(writing_moves, item)
            elif section == "guardrails":
                _add_item(guardrails, item)
            elif section == "source_refs":
                _add_item(source_refs, item)

    return {
        "title": title,
        "pattern_features": pattern_features,
        "writing_moves": writing_moves,
        "guardrails": guardrails,
        "source_refs": source_refs,
    }


def load_entries() -> List[Entry]:
    if not HOT_CORE_DIR.is_dir():
        raise SystemExit(f"FAIL: missing hot core dir: {HOT_CORE_DIR}")
    if not INDEX_PATH.is_file():
        raise SystemExit(f"FAIL: missing index: {INDEX_PATH}")

    index_obj = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    if not isinstance(index_obj, list):
        raise SystemExit("FAIL: hot core index must be a list")

    entries: List[Entry] = []
    for item in sorted(index_obj, key=lambda x: str(x.get("id", ""))):
        if not isinstance(item, dict):
            continue
        eid = str(item.get("id") or "").strip()
        cat = str(item.get("type") or "").strip()
        rel_path = str(item.get("path") or "").strip()
        if not eid or not cat or not rel_path:
            continue
        md_path = HOT_CORE_DIR / rel_path
        if not md_path.is_file():
            raise SystemExit(f"FAIL: missing entry file: {md_path}")

        md = _parse_md(md_path)
        title = md.get("title") or eid
        writing_moves = _stable_list(md.get("writing_moves"))
        pattern_features = _stable_list(md.get("pattern_features"))
        guardrails = _stable_list(md.get("guardrails"))
        source_refs = _stable_list(md.get("source_refs"))

        entries.append(
            Entry(
                id=eid,
                category=cat,
                title=str(title).strip() or eid,
                writing_moves=writing_moves,
                pattern_features=pattern_features,
                guardrails=guardrails,
                source_refs=source_refs,
            )
        )

    # deterministic global order (E1)
    entries.sort(key=lambda e: e.id)
    return entries


def _matches_any_feature(entry: Entry, want: List[str]) -> bool:
    s = set(entry.pattern_features)
    return any(w in s for w in want)


def select_pack(entries: List[Entry], pack: str) -> List[Entry]:
    if pack == "structure":
        # outline or technique
        cand = [e for e in entries if e.category in ("outline", "technique")]
    elif pack == "conflict":
        # scene or technique AND has focus:conflict
        cand = [e for e in entries if e.category in ("scene", "technique") and _matches_any_feature(e, ["focus:conflict"])]
    elif pack == "character":
        # technique or knowhow AND has focus:character-profile
        cand = [e for e in entries if e.category in ("technique", "knowhow") and _matches_any_feature(e, ["focus:character-profile"])]
    else:
        raise SystemExit(f"FAIL: unknown pack: {pack}")

    cand.sort(key=lambda e: e.id)
    return cand[:PACK_LIMIT]


def build_prompt_text(pack: str, entry: Entry) -> str:
    header = HEADER_BY_PACK[pack]
    lines: List[str] = [header.rstrip("\n"), ""]
    # writing_moves
    for m in entry.writing_moves:
        lines.append(f"- {m}")
    # guardrails (optional)
    if entry.guardrails:
        lines.append("")
        lines.append("Guardrails:")
        for g in entry.guardrails:
            lines.append(f"- {g}")
    return "\n".join(lines).rstrip("\n") + "\n"


def build_output(entries: List[Entry]) -> Dict[str, Any]:
    packs_out: Dict[str, List[Dict[str, Any]]] = {}
    for pack in PACKS:
        selected = select_pack(entries, pack)
        pack_list: List[Dict[str, Any]] = []
        for e in selected:
            pack_list.append(
                {
                    "template_id": f"decomp_{pack}_{e.id}",
                    "pack": pack,
                    "entry_id": e.id,
                    "title": e.title,
                    "prompt_text": build_prompt_text(pack, e),
                    "pattern_features": e.pattern_features,
                    "writing_moves": e.writing_moves,
                    "guardrails": e.guardrails,
                    "source_refs": e.source_refs,
                }
            )
        packs_out[pack] = pack_list

    # Deterministic metadata: DO NOT include time in file output.
    # (TaskCard asked for generated_utc, but that would break byte-identical determinism.
    # We instead output a deterministic constant.)
    out = {
        "version": "v1",
        "source": "knowledge_hot_core",
        "generated_utc": "DETERMINISTIC",
        "packs": packs_out,
    }
    return out


def main() -> None:
    entries = load_entries()
    out = build_output(entries)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=True, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"OK: wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
