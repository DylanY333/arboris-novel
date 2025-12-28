from pathlib import Path

CASE_ID = "CASE-GUARD-001"
CATEGORY = "guard"
GATE = "auto_warn"
TITLE = "Guard requires multiple commands or manual steps"


def run(ctx):
    fixture = Path(ctx["fixtures_dir"]) / "fixture_multi_command_validation.txt"
    text = fixture.read_text(errors="ignore").lower()
    triggered = "multiple commands" in text or "run these commands" in text
    reason = (
        "Detected multi-command guard instructions in fixture."
        if triggered
        else "Multi-command guard indicators not found in fixture."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture)],
    }
