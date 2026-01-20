from pathlib import Path


def test_pm_backlog_signal_block_tokens_present():
    policy_path = Path("docs/mswea/contracts/taskcard_renderer_generation_policy_v2.md")
    text = policy_path.read_text(encoding="utf-8")

    required_tokens = [
        "PM_BACKLOG_SIGNAL_BLOCK",
        "./scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh",
        "docs/mswea/evidence/taskmap_reconciliation_v1.json",
        "AUTHORITATIVE_SOURCE",
        "BACKLOG_TOTAL",
        "BACKLOG_BY_TRACK",
        "REASON=TASKMAP_SCHEMA_MISMATCH",
    ]

    missing = [token for token in required_tokens if token not in text]
    assert not missing, f"Missing tokens in policy: {missing}"
