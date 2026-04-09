#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE_PATH = ROOT / "task_registry/novel_engine_registry_v1.json"
VOICE_PATH = ROOT / "task_registry/voice_registry_v1.json"
DOC_ENGINE = ROOT / "docs/contract/novel_engine_registry_v1.md"
DOC_VOICE = ROOT / "docs/contract/voice_registry_v1.md"
OUT_DIR = ROOT / "artifacts/governance/engine_registry_v1"
OUT_JSON = OUT_DIR / "engine_registry_receipt_v1.json"
OUT_MD = OUT_DIR / "engine_registry_receipt_v1.md"

REQUIRED_ENGINE_IDS = {
    "ENG-EXPLOSIVE-INVESTIGATION",
    "ENG-RULES-COGNITIVE-SURVIVAL",
    "ENG-COMIC-RULE-DISRUPTION",
    "ENG-EMOTIONAL-STATUS-ASCENT",
}
REQUIRED_VOICE_IDS = {
    "shen_chaosheng_v1",
    "ruan_wudeng_v1",
    "gu_huanzhe_v1",
}
REQUIRED_ENGINE_FIELDS = {
    "engine_id",
    "engine_name",
    "engine_version",
    "engine_family",
    "compatibility_matrix",
    "promotion_source",
    "target_reader_effects",
    "reader_effect_rubric_ref",
    "activation_conditions",
    "required_artifacts",
    "chapter_pressure_rules",
    "scene_pressure_rules",
    "hook_types",
    "voice_constraints_ref",
    "world_coupling_requirements",
    "obligation_requirements",
    "forbidden_moves",
    "anti_patterns",
    "prompt_overlay_ref",
    "eval_bundle_ref",
    "repair_playbook_ref",
}
REQUIRED_VOICE_FIELDS = {
    "character_id",
    "voice_signature",
    "lexical_bias",
    "forbidden_phrases",
    "decision_order",
    "conflict_response_order",
    "forbidden_behaviors",
    "forbidden_decision_patterns",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    engine_registry = load_json(ENGINE_PATH)
    voice_registry = load_json(VOICE_PATH)
    errors: list[str] = []

    engines = engine_registry.get("engines", [])
    voices = voice_registry.get("voices", [])

    engine_ids = {row.get("engine_id") for row in engines}
    voice_ids = {row.get("character_id") for row in voices}

    if REQUIRED_ENGINE_IDS != engine_ids:
        errors.append(f"engine_ids_mismatch:{sorted(engine_ids)}")
    if REQUIRED_VOICE_IDS != voice_ids:
        errors.append(f"voice_ids_mismatch:{sorted(voice_ids)}")

    for engine in engines:
        missing = sorted(REQUIRED_ENGINE_FIELDS - set(engine.keys()))
        if missing:
            errors.append(f"engine_missing_fields:{engine.get('engine_id')}:{','.join(missing)}")
        if engine.get("promotion_source") != "M14/V4":
            errors.append(f"engine_promotion_source_invalid:{engine.get('engine_id')}")

    for voice in voices:
        missing = sorted(REQUIRED_VOICE_FIELDS - set(voice.keys()))
        if missing:
            errors.append(f"voice_missing_fields:{voice.get('character_id')}:{','.join(missing)}")

    doc_engine_text = DOC_ENGINE.read_text(encoding="utf-8")
    doc_voice_text = DOC_VOICE.read_text(encoding="utf-8")
    if "ENG-EXPLOSIVE-INVESTIGATION" not in doc_engine_text:
        errors.append("engine_doc_missing_seed_family")
    if "forbidden_decision_patterns" not in doc_voice_text:
        errors.append("voice_doc_missing_forbidden_decision_patterns")

    report = {
        "schema": "engine_registry_receipt_v1",
        "status": "PASS" if not errors else "FAIL",
        "engine_count": len(engines),
        "voice_count": len(voices),
        "engine_ids": sorted(engine_ids),
        "voice_ids": sorted(voice_ids),
        "required_engine_fields": sorted(REQUIRED_ENGINE_FIELDS),
        "required_voice_fields": sorted(REQUIRED_VOICE_FIELDS),
        "errors": errors,
        "engine_registry_path": str(ENGINE_PATH),
        "voice_registry_path": str(VOICE_PATH),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Engine Registry Receipt v1",
        "",
        f"- status: `{report['status']}`",
        f"- engine_count: `{report['engine_count']}`",
        f"- voice_count: `{report['voice_count']}`",
        f"- engine_registry_path: `{report['engine_registry_path']}`",
        f"- voice_registry_path: `{report['voice_registry_path']}`",
        f"- errors: `{len(errors)}`",
    ]
    lines.extend([f"- error: `{item}`" for item in errors] or ["- error: none"])
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if errors:
        print(f"RESULT=FAIL errors={len(errors)}")
        return 1
    print("RESULT=PASS engine_registry_receipt_v1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
