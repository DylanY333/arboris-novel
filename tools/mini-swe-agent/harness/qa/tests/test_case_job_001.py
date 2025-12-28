from pathlib import Path

CASE_ID = "CASE-JOB-001"
CATEGORY = "job"
GATE = "auto_warn"
TITLE = "Job fields missing"


def run(ctx):
    fixture = Path(ctx["fixtures_dir"]) / "fixture_job_missing_fields.job.md"
    text = fixture.read_text(errors="ignore").lower()
    triggered = "missing field" in text or "taskid missing" in text
    reason = (
        "Detected missing job field markers in fixture."
        if triggered
        else "Missing job field markers not found in fixture."
    )
    return {
        "triggered": triggered,
        "reason": reason,
        "evidence_files": [str(fixture)],
    }
