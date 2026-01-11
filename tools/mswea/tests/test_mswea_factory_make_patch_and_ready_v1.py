import json
import subprocess
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def test_make_patch_and_ready_dry_run(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    _run(["git", "init"], repo_root)
    (repo_root / "sample.txt").write_text("hello\n", encoding="utf-8")
    _run(["git", "add", "sample.txt"], repo_root)
    _run(["git", "commit", "-m", "init"], repo_root)

    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    result = _run(
        [
            "python3",
            "scripts/tools/mswea_factory_make_patch_and_ready_v1.py",
            "--task-id",
            "FACTORY-049-IMPL-001",
            "--factory-root",
            str(factory_root),
            "--commit-message",
            "test",
            "--guards",
            "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh",
            "--add-files",
            "sample.txt",
        ],
        repo_root,
    )

    assert result.returncode == 0
    patch_path = factory_root / "artifacts" / "patches" / "FACTORY-049-IMPL-001" / "FACTORY-049-IMPL-001.cached.patch"
    ready_path = factory_root / "decision_inbox" / "seal_requests" / "FACTORY-049-IMPL-001.ready.json"
    assert patch_path.exists()
    assert ready_path.exists()

    payload = json.loads(ready_path.read_text(encoding="utf-8"))
    assert payload["schema"] == "factory_seal_request_v1"
    assert payload["request_id"] == "FACTORY-049-IMPL-001"
