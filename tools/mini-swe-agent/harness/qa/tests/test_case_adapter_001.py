from pathlib import Path

CASE_ID = "CASE-ADAPTER-001"
CATEGORY = "adapter"
GATE = "auto_warn"
TITLE = "Adapter exitcode non-zero"


def run(ctx):
    fixture = Path(ctx["fixtures_dir"]) / "fixture_adapter_exitcode_1"
    text = fixture.read_text(errors="ignore").lower()
    triggered = "exitcode" in text and "1" in text
    reason = (
        "Detected non-zero adapter exitcode in fixture."
        if triggered
        else "Adapter exitcode marker not found in fixture."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture)],
    }
