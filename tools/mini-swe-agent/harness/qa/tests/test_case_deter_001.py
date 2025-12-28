from pathlib import Path
import json

CASE_ID = "CASE-DETER-001"
CATEGORY = "determinism"
GATE = "auto_warn"
TITLE = "Non-deterministic outputs"


def run(ctx):
    fixture_a = Path(ctx["fixtures_dir"]) / "fixture_output_a.json"
    fixture_b = Path(ctx["fixtures_dir"]) / "fixture_output_b.json"
    raw_a = fixture_a.read_text(errors="ignore")
    raw_b = fixture_b.read_text(errors="ignore")
    try:
        data_a = json.loads(raw_a)
        data_b = json.loads(raw_b)
    except json.JSONDecodeError:
        data_a = {}
        data_b = {}
    triggered = raw_a != raw_b or data_a != data_b
    reason = (
        "Detected non-deterministic output differences between fixtures."
        if triggered
        else "No output differences detected between fixtures."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture_a), str(fixture_b)],
    }
