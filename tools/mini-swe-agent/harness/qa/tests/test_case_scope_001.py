from pathlib import Path

CASE_ID = "CASE-SCOPE-001"
CATEGORY = "scope"
GATE = "auto_fail"
TITLE = "Scope violation or forbidden path touched"


def run(ctx):
    fixture = Path(ctx["fixtures_dir"]) / "fixture_patch_scope_violation.patch"
    text = fixture.read_text(errors="ignore").lower()
    triggered = "scope violation" in text or "outside tools/mini-swe-agent" in text
    reason = (
        "Detected scope violation keywords in patch fixture."
        if triggered
        else "Scope violation keywords not found in patch fixture."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture)],
    }
