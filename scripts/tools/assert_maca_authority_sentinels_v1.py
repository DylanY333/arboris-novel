#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SENTINEL_DIR = ROOT / ".novel_system_authority"
OUT_DIR = ROOT / "artifacts/governance/hostlock_v2"
OUT_JSON = OUT_DIR / "authority_receipt_v1.json"
OUT_MD = OUT_DIR / "authority_receipt_v1.md"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def within_roots(path: Path, roots: list[Path]) -> bool:
    for root in roots:
        try:
            path.resolve().relative_to(root.resolve())
            return True
        except ValueError:
            continue
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--final-output-path", action="append", default=[])
    args = parser.parse_args()

    engine = load_json(SENTINEL_DIR / "ENGINE_AUTHORITY_SENTINEL.json")
    narrative = load_json(SENTINEL_DIR / "NARRATIVE_AUTHORITY_SENTINEL.json")
    durable_roots = [Path(path) for path in engine["durable_output_roots"]]
    final_outputs = [Path(path) for path in args.final_output_path]

    checks = []
    for final_output in final_outputs:
        checks.append(
            {
                "path": str(final_output),
                "exists": final_output.exists(),
                "durable_root_ok": final_output.exists() and within_roots(final_output, durable_roots),
            }
        )

    report = {
        "schema": "authority_receipt_v1",
        "generated_at_utc": utc_now(),
        "repo_root": str(ROOT),
        "engine_authority_ok": engine["repo_root"] == str(ROOT),
        "narrative_authority_ok": narrative["repo_root"] == str(ROOT),
        "durable_output_roots": [str(path) for path in durable_roots],
        "final_outputs_checked": checks,
    }
    report["final_outputs_ok"] = all(item["exists"] and item["durable_root_ok"] for item in checks)
    report["overall_ok"] = (
        report["engine_authority_ok"]
        and report["narrative_authority_ok"]
        and report["final_outputs_ok"]
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_lines = [
        "# Authority Receipt v1",
        "",
        f"- generated_at_utc: `{report['generated_at_utc']}`",
        f"- repo_root: `{report['repo_root']}`",
        f"- engine_authority_ok: `{report['engine_authority_ok']}`",
        f"- narrative_authority_ok: `{report['narrative_authority_ok']}`",
        f"- final_outputs_ok: `{report['final_outputs_ok']}`",
        f"- overall_ok: `{report['overall_ok']}`",
        "",
        "## Final Outputs",
        "",
    ]
    for item in checks:
        md_lines.append(
            f"- `{item['path']}` exists=`{item['exists']}` durable_root_ok=`{item['durable_root_ok']}`"
        )
    OUT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    if report["overall_ok"]:
        print(f"RESULT=PASS receipt={OUT_JSON}")
        return 0
    print(f"RESULT=FAIL receipt={OUT_JSON}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
