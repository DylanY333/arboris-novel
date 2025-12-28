#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT_DIR=$(CDPATH= cd -- "$SCRIPT_DIR/../.." && pwd)
RUN_ID=${RUN_ID:-$(date -u +"%Y%m%dT%H%M%SZ")-$$}
RUN_DIR="$ROOT_DIR/.mswea/qa_runs/$RUN_ID"

mkdir -p "$RUN_DIR"

export RUN_ID
export RUN_DIR
export FIXTURES_DIR="$SCRIPT_DIR/fixtures"
export TESTS_DIR="$SCRIPT_DIR/tests"

PYTHON_BIN=${PYTHON_BIN:-python3}

"$PYTHON_BIN" - <<'PY'
import glob
import importlib.util
import json
import os
import shutil
import sys
from pathlib import Path

run_id = os.environ["RUN_ID"]
run_dir = os.environ["RUN_DIR"]
fixtures_dir = os.environ["FIXTURES_DIR"]
tests_dir = os.environ["TESTS_DIR"]

case_root = Path(run_dir) / "cases"
case_root.mkdir(parents=True, exist_ok=True)

results = []
errors = 0

for test_path in sorted(glob.glob(os.path.join(tests_dir, "test_case_*.py"))):
    module_name = f"mswea_{Path(test_path).stem}"
    spec = importlib.util.spec_from_file_location(module_name, test_path)
    if spec is None or spec.loader is None:
        errors += 1
        continue
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        errors += 1
        continue

    case_id = getattr(module, "CASE_ID", Path(test_path).stem.upper())
    category = getattr(module, "CATEGORY", "unknown")
    gate = getattr(module, "GATE", "auto_warn")
    title = getattr(module, "TITLE", "")

    case_dir = case_root / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    evidence_dir = case_dir / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    ctx = {
        "fixtures_dir": fixtures_dir,
        "run_dir": run_dir,
        "case_dir": str(case_dir),
    }

    triggered = False
    reason = ""
    evidence_files = []
    try:
        result = module.run(ctx)
        triggered = bool(result.get("triggered"))
        reason = result.get("reason", "")
        evidence_files = result.get("evidence_files", [])
    except Exception as exc:
        reason = f"Exception during test: {exc}"
        errors += 1

    if not triggered:
        status = "PASS"
    elif gate == "auto_fail":
        status = "HIT_FAIL"
    elif gate in ("auto_warn", "human_review"):
        status = "HIT_WARN"
    else:
        status = "HIT_WARN"

    copied = []
    for evidence_path in evidence_files:
        src = Path(evidence_path)
        if not src.exists():
            continue
        dest = evidence_dir / src.name
        shutil.copyfile(src, dest)
        copied.append(str(dest))

    (case_dir / "log.txt").write_text(reason + "\n", encoding="utf-8")

    result_entry = {
        "case_id": case_id,
        "title": title,
        "category": category,
        "gate": gate,
        "status": status,
        "reason": reason,
        "evidence": copied,
    }
    (case_dir / "result.json").write_text(
        json.dumps(result_entry, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    results.append(result_entry)

counts = {"PASS": 0, "HIT_WARN": 0, "HIT_FAIL": 0}
for entry in results:
    counts[entry["status"]] = counts.get(entry["status"], 0) + 1

summary_json = {
    "run_id": run_id,
    "results": results,
    "counts": counts,
}
Path(run_dir, "summary.json").write_text(
    json.dumps(summary_json, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)

summary_lines = [
    "# Dry Sandbox QA Summary",
    "",
    f"Run ID: {run_id}",
    f"Total cases: {len(results)}",
    f"PASS: {counts.get('PASS', 0)} | HIT_WARN: {counts.get('HIT_WARN', 0)} | HIT_FAIL: {counts.get('HIT_FAIL', 0)}",
    "",
    "## Gate Policy (gate hits, not suite failures)",
    "- auto_fail -> HIT_FAIL",
    "- auto_warn -> HIT_WARN",
    "- human_review -> HIT_WARN",
    "",
    "## Results",
]
for entry in results:
    summary_lines.append(
        f"- {entry['case_id']} | {entry['status']} | {entry['gate']} | {entry['reason']}"
    )

Path(run_dir, "summary.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")

if errors:
    sys.exit(1)
PY
