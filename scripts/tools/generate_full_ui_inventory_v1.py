#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ROUTER = ROOT / "frontend/src/router/index.ts"
OUT_DIR = ROOT / "artifacts/qa/full_ui_allbuttons_v1"
OUT_JSON = OUT_DIR / "ui_inventory_v1.json"
OUT_MD = OUT_DIR / "ui_inventory_v1.md"

SURFACES = {
    "dashboard": {
        "label_zh": "主控制台",
        "route_names": ["Dashboard"],
        "paths": ["/", "/dashboard"],
        "component_candidates": [ROOT / "frontend/src/views/MainDashboardView.vue"],
    },
    "inspiration": {
        "label_zh": "靈感模式",
        "route_names": ["ChatAssistant", "InspirationCapture"],
        "paths": ["/chat-assistant", "/inspiration/capture"],
        "component_candidates": [
            ROOT / "frontend/src/views/ChatAssistant.vue",
            ROOT / "frontend/src/views/InspirationCaptureView.vue",
        ],
    },
    "outline": {
        "label_zh": "四層大綱",
        "route_names": ["NovelDetail"],
        "paths": ["/novel/:id"],
        "component_candidates": [
            ROOT / "frontend/src/views/NovelDetail.vue",
            ROOT / "frontend/src/components/writing-desk/WDGenerateOutlineModal.vue",
        ],
    },
    "prompt_studio": {
        "label_zh": "Prompt Studio",
        "route_names": ["PromptLibrary"],
        "paths": ["/prompt-library"],
        "component_candidates": [ROOT / "frontend/src/views/PromptLibraryView.vue"],
    },
    "fusion": {
        "label_zh": "世界書融合",
        "route_names": ["WorldbookManager"],
        "paths": ["/worldbook"],
        "component_candidates": [
            ROOT / "frontend/src/views/WorldbookManagerView.vue",
            ROOT / "frontend/src/components/worldbook/WorldbookFusionPanel.vue",
        ],
    },
    "writingdesk": {
        "label_zh": "寫作桌面",
        "route_names": ["WritingDesk"],
        "paths": ["/writing-desk"],
        "component_candidates": [ROOT / "frontend/src/views/WritingDesk.vue"],
    },
    "longform": {
        "label_zh": "長篇工作區",
        "route_names": ["NovelWorkspace"],
        "paths": ["/workspace"],
        "component_candidates": [ROOT / "frontend/src/views/NovelWorkspace.vue"],
    },
    "lisa": {
        "label_zh": "Lisa 助理",
        "route_names": ["WritingDesk"],
        "paths": ["/writing-desk"],
        "component_candidates": [
            ROOT / "frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue"
        ],
    },
    "admin": {
        "label_zh": "管理後台",
        "route_names": ["Admin"],
        "paths": ["/admin"],
        "component_candidates": [ROOT / "frontend/src/views/AdminView.vue"],
    },
    "debug": {
        "label_zh": "除錯面",
        "route_names": ["RAGDebug", "RAGDebugAlt", "RAGDebugPanelV3"],
        "paths": ["/rag-debug", "/rag/debug", "/rag/debug/v3"],
        "component_candidates": [
            ROOT / "frontend/src/views/RAGDebugView.vue",
            ROOT / "frontend/src/views/rag/RAGDebugPanelV3.vue",
        ],
    },
    "trace": {
        "label_zh": "追蹤面",
        "route_names": ["StoryContextInspector", "WritingReport"],
        "paths": ["/story/context-inspector", "/writing-report"],
        "component_candidates": [
            ROOT / "frontend/src/views/story/ContextInspectorView.vue",
            ROOT / "frontend/src/views/WritingReportView.vue",
        ],
    },
    "diagnostic": {
        "label_zh": "診斷面",
        "route_names": ["TokenDashboard", "ModelCouncil"],
        "paths": ["/token-dashboard", "/council"],
        "component_candidates": [
            ROOT / "frontend/src/views/TokenDashboard.vue",
            ROOT / "frontend/src/views/CouncilPanel.vue",
        ],
    },
}

ROUTE_RE = re.compile(
    r"path:\s*'(?P<path>[^']+)'[\s\S]*?name:\s*'(?P<name>[^']+)'[\s\S]*?"
    r"component:\s*\(\)\s*=>\s*import\('(?P<component>[^']+)'\)[\s\S]*?"
    r"title:\s*'(?P<title>[^']+)'",
    re.MULTILINE,
)
BUTTON_RE = re.compile(r"<button(?P<attrs>[^>]*)>(?P<label>[\s\S]*?)</button>", re.IGNORECASE)
LINK_RE = re.compile(
    r"<router-link(?P<attrs>[^>]*)>(?P<label>[\s\S]*?)</router-link>",
    re.IGNORECASE,
)
CLICK_RE = re.compile(r'@click(?:\.\w+)?="([^"]+)"')
TO_RE = re.compile(r':?to="([^"]+)"')
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def clean_label(raw: str) -> str:
    return WS_RE.sub(" ", TAG_RE.sub(" ", raw)).strip() or "(no-label)"


def parse_routes() -> list[dict[str, str]]:
    return [match.groupdict() for match in ROUTE_RE.finditer(ROUTER.read_text(encoding="utf-8"))]


def collect_controls(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    controls: list[dict[str, Any]] = []
    for index, match in enumerate(BUTTON_RE.finditer(text), start=1):
        attrs = match.group("attrs")
        click_match = CLICK_RE.search(attrs)
        controls.append(
            {
                "control_id": f"{path.stem}-button-{index}",
                "type": "button",
                "label": clean_label(match.group("label")),
                "click_handler": click_match.group(1) if click_match else None,
            }
        )
    for index, match in enumerate(LINK_RE.finditer(text), start=1):
        attrs = match.group("attrs")
        to_match = TO_RE.search(attrs)
        controls.append(
            {
                "control_id": f"{path.stem}-router-link-{index}",
                "type": "router-link",
                "label": clean_label(match.group("label")),
                "target": to_match.group(1) if to_match else None,
            }
        )
    return controls


def build_surface(route_rows: list[dict[str, str]], surface_id: str, spec: dict[str, Any]) -> dict[str, Any]:
    matches = [
        row
        for row in route_rows
        if row["name"] in spec["route_names"]
        or row["path"] in spec["paths"]
        or any(candidate.name in row["component"] for candidate in spec["component_candidates"])
    ]
    component_paths = [str(path) for path in spec["component_candidates"] if path.exists()]
    controls: list[dict[str, Any]] = []
    for component in spec["component_candidates"]:
        controls.extend(collect_controls(component))
    return {
        "surface_id": surface_id,
        "label_zh": spec["label_zh"],
        "expected_route_names": spec["route_names"],
        "expected_paths": spec["paths"],
        "route_found": bool(matches),
        "component_found": bool(component_paths),
        "matched_routes": matches,
        "component_paths": component_paths,
        "controls": controls,
        "control_count": len(controls),
    }


def build_report() -> dict[str, Any]:
    routes = parse_routes()
    surfaces = [build_surface(routes, surface_id, spec) for surface_id, spec in SURFACES.items()]
    return {
        "schema": "ui_inventory_v1",
        "generated_at_utc": utc_now(),
        "repo_root": str(ROOT),
        "router_path": str(ROUTER),
        "required_surface_count": len(SURFACES),
        "route_count": len(routes),
        "surface_coverage": {
            "route_found_count": sum(1 for surface in surfaces if surface["route_found"]),
            "component_found_count": sum(1 for surface in surfaces if surface["component_found"]),
            "control_count": sum(surface["control_count"] for surface in surfaces),
        },
        "surfaces": surfaces,
    }


def render_md(report: dict[str, Any]) -> str:
    lines = [
        "# UI Inventory v1",
        "",
        f"- generated_at_utc: `{report['generated_at_utc']}`",
        f"- repo_root: `{report['repo_root']}`",
        f"- required_surface_count: `{report['required_surface_count']}`",
        f"- route_found_count: `{report['surface_coverage']['route_found_count']}`",
        f"- component_found_count: `{report['surface_coverage']['component_found_count']}`",
        f"- control_count: `{report['surface_coverage']['control_count']}`",
        "",
        "## Surfaces",
        "",
    ]
    for surface in report["surfaces"]:
        lines.append(f"### {surface['surface_id']} / {surface['label_zh']}")
        lines.append("")
        lines.append(f"- route_found: `{surface['route_found']}`")
        lines.append(f"- component_found: `{surface['component_found']}`")
        lines.append(f"- control_count: `{surface['control_count']}`")
        if surface["matched_routes"]:
            lines.append("- matched_routes:")
            for row in surface["matched_routes"]:
                lines.append(f"  - `{row['name']}` `{row['path']}` `{row['title']}`")
        if surface["component_paths"]:
            lines.append("- component_paths:")
            for path in surface["component_paths"]:
                lines.append(f"  - `{path}`")
        if surface["controls"]:
            lines.append("- controls:")
            for control in surface["controls"]:
                detail = control.get("click_handler") or control.get("target") or "-"
                lines.append(f"  - `{control['type']}` `{control['label']}` -> `{detail}`")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    report = build_report()
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_md(report) + "\n", encoding="utf-8")
    print(f"RESULT=PASS output_json={OUT_JSON} output_md={OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
