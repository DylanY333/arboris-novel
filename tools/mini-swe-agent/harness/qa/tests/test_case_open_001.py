from pathlib import Path

CASE_ID = "CASE-OPEN-001"
CATEGORY = "ssot"
GATE = "auto_fail"
TITLE = "OpenSpec gate not passed"


def run(ctx):
    fixture = Path(ctx["fixtures_dir"]) / "fixture_openspec_gate.md"
    text = fixture.read_text(errors="ignore").lower()
    triggered = "openspec gate not pass" in text or "proposal not approved" in text
    reason = (
        "Detected OpenSpec gate failure markers in fixture."
        if triggered
        else "OpenSpec gate failure markers not found in fixture."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture)],
    }
