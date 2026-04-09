#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VIEW_PATH = ROOT / "frontend/src/views/MainDashboardView.vue"
ROUTER_PATH = ROOT / "frontend/src/router/index.ts"
OUT_DIR = ROOT / "artifacts/qa/dashboard_journey_surface_v1"
OUT_JSON = OUT_DIR / "dashboard_journey_surface_v1.json"
OUT_MD = OUT_DIR / "dashboard_journey_surface_v1.md"

PRIMARY = [
    ("靈感模式", "InspirationCapture", "primary-entry-inspiration"),
    ("四層大綱", "StoryEngine", "primary-entry-outline"),
    ("Prompt Studio", "PromptLibrary", "primary-entry-prompt"),
    ("世界書融合", "WorldbookManager", "primary-entry-worldbook"),
    ("長篇工作區", "WritingDesk", "primary-entry-writingdesk"),
]

SECONDARY = [
    ("管理台", "Admin", "secondary-entry-admin"),
    ("除錯台", "RAGDebug", "secondary-entry-debug"),
    ("追蹤面", "StoryContextInspector", "secondary-entry-trace"),
    ("診斷面", "TokenDashboard", "secondary-entry-diagnostic"),
]


def assert_contains(text: str, needle: str, bucket: list[str], label: str) -> None:
    if needle not in text:
        bucket.append(f"{label}:{needle}")


def main() -> int:
    missing: list[str] = []
    view_text = VIEW_PATH.read_text()
    router_text = ROUTER_PATH.read_text()

    for label, route_name, test_id in PRIMARY + SECONDARY:
        assert_contains(view_text, label, missing, "missing_label")
        assert_contains(view_text, route_name, missing, "missing_route_reference_in_view")
        assert_contains(view_text, test_id, missing, "missing_testid")
        assert_contains(router_text, route_name, missing, "missing_route_in_router")

    result = {
        "schema": "dashboard_journey_surface_v1",
        "status": "PASS" if not missing else "FAIL",
        "primary_entry_count": len(PRIMARY),
        "secondary_entry_count": len(SECONDARY),
        "required_route_count": len(PRIMARY) + len(SECONDARY),
        "missing": missing,
        "view_path": str(VIEW_PATH),
        "router_path": str(ROUTER_PATH),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    OUT_MD.write_text(
        "\n".join(
            [
                "# Dashboard Journey Surface v1",
                "",
                f"- status: {result['status']}",
                f"- primary_entry_count: {result['primary_entry_count']}",
                f"- secondary_entry_count: {result['secondary_entry_count']}",
                f"- required_route_count: {result['required_route_count']}",
                f"- view_path: `{result['view_path']}`",
                f"- router_path: `{result['router_path']}`",
                f"- missing_count: {len(missing)}",
            ]
            + ([f"- missing: `{item}`" for item in missing] if missing else ["- missing: none"])
        )
        + "\n"
    )

    if missing:
        print(f"RESULT=FAIL missing={len(missing)}")
        return 1

    print("RESULT=PASS dashboard_journey_surface_v1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
