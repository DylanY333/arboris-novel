import subprocess
from pathlib import Path


def test_seal_worker_dry_run_outputs_required_lines(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    ready_dir = factory_root / "decision_inbox" / "seal_requests"
    ready_dir.mkdir(parents=True, exist_ok=True)

    ready_path = ready_dir / "FACTORY-055-IMPL-001.ready.json"
    ready_path.write_text(
        """
{
  "schema": "factory_seal_request_v1",
  "request_id": "FACTORY-055-IMPL-001",
  "repo": "arboris-novel-v1.1.0-enhanced",
  "git_station_root": "/tmp/gitstation",
  "source_branch": "task/next",
  "merge_chain": ["ci/finalized", "main"],
  "guards": [
    "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh",
    "./scripts/guards/mswea_factory_055_impl_001_v1_run_all.sh"
  ]
}
""".strip()
        + "\n",
        encoding="utf-8",
    )

    repo_root = Path(__file__).resolve().parents[3]
    tool_path = repo_root / "scripts" / "tools" / "mswea_factory_seal_worker_v1.py"
    result = subprocess.run(
        ["python3", str(tool_path), "--factory-root", str(factory_root), "--dry-run"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "SEAL_WORKER_MODE=DRY_RUN" in result.stdout
    assert "READY_COUNT=1" in result.stdout
    assert "IDEMPOTENCY_KEY=request_id" in result.stdout
    assert "DOCTOR_STEP=INVOKED" in result.stdout
    assert "PATCH_POLICY_STEP=INVOKED" in result.stdout
    assert "PATCH_APPLY_STEP=SKIPPED_DRY_RUN" in result.stdout
    assert "GUARDS_STEP=SKIPPED_DRY_RUN" in result.stdout
    assert "SEAL_CHAIN_STEP=SKIPPED_DRY_RUN" in result.stdout
