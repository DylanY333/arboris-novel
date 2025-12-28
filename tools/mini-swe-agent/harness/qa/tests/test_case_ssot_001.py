from pathlib import Path

CASE_ID = "CASE-SSOT-001"
CATEGORY = "ssot"
GATE = "auto_warn"
TITLE = "SSOT drift or constants mismatch"


def run(ctx):
    fixture = Path(ctx["fixtures_dir"]) / "fixture_constants_mismatch.md"
    text = fixture.read_text(errors="ignore").lower()
    triggered = "ssot drift" in text or "constants mismatch" in text
    reason = (
        "Detected SSOT drift or constants mismatch in fixture."
        if triggered
        else "SSOT drift keywords not found in fixture."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture)],
    }
