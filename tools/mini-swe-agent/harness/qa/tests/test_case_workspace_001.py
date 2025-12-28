from pathlib import Path

CASE_ID = "CASE-WORKSPACE-001"
CATEGORY = "workspace"
GATE = "auto_warn"
TITLE = "Workspace not clean"


def run(ctx):
    fixture = Path(ctx["fixtures_dir"]) / "fixture_workspace_dirty_status.txt"
    text = fixture.read_text(errors="ignore")
    triggered = any(line.startswith(" M ") or line.startswith("??") for line in text.splitlines())
    reason = (
        "Detected dirty workspace markers in fixture."
        if triggered
        else "Dirty workspace markers not found in fixture."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture)],
    }
