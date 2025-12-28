from pathlib import Path

CASE_ID = "CASE-EVID-001"
CATEGORY = "evidence"
GATE = "auto_warn"
TITLE = "Stdout truncated or pager output"


def run(ctx):
    fixture = Path(ctx["fixtures_dir"]) / "fixture_stdout_truncated.txt"
    text = fixture.read_text(errors="ignore").lower()
    triggered = "stdout truncated" in text or "pager" in text
    reason = (
        "Detected truncated stdout indicator in fixture."
        if triggered
        else "Truncation indicators not found in fixture."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture)],
    }
