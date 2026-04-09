#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUEST_SCHEMA = ROOT / "docs/contract/openclaw_assistant_request_v1.json"
RESPONSE_SCHEMA = ROOT / "docs/contract/openclaw_assistant_response_v1.json"
PANEL_VIEW = ROOT / "frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue"
API_FILE = ROOT / "frontend/src/api/openclawAssistant.ts"
SCHEMA_FILE = ROOT / "backend/app/schemas/openclaw_assistant.py"
SERVICE_FILE = ROOT / "backend/app/services/openclaw_assistant_service.py"
OUT_DIR = ROOT / "artifacts/qa/openclaw_panel_v3"
OUT_JSON = OUT_DIR / "openclaw_panel_contract_v1.json"
OUT_MD = OUT_DIR / "openclaw_panel_contract_v1.md"

EXPECTED_INTENTS = ["research", "outline", "draft", "rewrite", "hook_repair", "prompt_review"]
EXPECTED_PANEL_LABELS = ["研究勘查", "大綱規劃", "正文草擬", "重寫修補", "鉤子修補", "提示詞審查"]
EXPECTED_RESPONSE_FIELDS = [
    "intent_label_zh",
    "memory_reads",
    "mutation_plan_ref",
    "rollbackability",
    "risk_flags",
    "evidence_ref",
    "safety_mode",
]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    request = load_json(REQUEST_SCHEMA)
    response = load_json(RESPONSE_SCHEMA)
    panel_text = PANEL_VIEW.read_text(encoding="utf-8")
    api_text = API_FILE.read_text(encoding="utf-8")
    schema_text = SCHEMA_FILE.read_text(encoding="utf-8")
    service_text = SERVICE_FILE.read_text(encoding="utf-8")
    errors: list[str] = []

    if request["properties"]["intent"]["enum"] != EXPECTED_INTENTS:
        errors.append("request_intent_enum_mismatch")

    response_required = set(response.get("required", []))
    for field in EXPECTED_RESPONSE_FIELDS:
        if field not in response_required:
            errors.append(f"response_required_missing:{field}")

    for label in EXPECTED_PANEL_LABELS:
        if label not in panel_text:
            errors.append(f"panel_label_missing:{label}")
    for field in EXPECTED_RESPONSE_FIELDS:
        if field not in api_text and field not in panel_text and field not in schema_text and field not in service_text:
            errors.append(f"contract_field_not_consumed:{field}")

    if "prompt_review_requires_reviewer_verdict" not in service_text:
        errors.append("service_missing_prompt_review_risk_flag")
    if "Lisa 寫作助理" not in panel_text:
        errors.append("panel_missing_chinese_title")
    if "snapshot_only" not in panel_text or "execute_guarded" not in panel_text:
        errors.append("panel_missing_safety_aliases")

    report = {
        "schema": "openclaw_panel_contract_v1",
        "status": "PASS" if not errors else "FAIL",
        "intent_count": len(EXPECTED_INTENTS),
        "intents": EXPECTED_INTENTS,
        "required_response_fields": EXPECTED_RESPONSE_FIELDS,
        "errors": errors,
        "panel_path": str(PANEL_VIEW),
        "api_path": str(API_FILE),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# OpenClaw Panel Contract v1",
        "",
        f"- status: `{report['status']}`",
        f"- intent_count: `{report['intent_count']}`",
        f"- panel_path: `{report['panel_path']}`",
        f"- api_path: `{report['api_path']}`",
        f"- errors: `{len(errors)}`",
    ]
    lines.extend([f"- error: `{item}`" for item in errors] or ["- error: none"])
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if errors:
        print(f"RESULT=FAIL errors={len(errors)}")
        return 1
    print("RESULT=PASS openclaw_panel_contract_v1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
