from __future__ import annotations

import subprocess
from pathlib import Path


def _run(argv: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(argv, cwd=str(cwd), check=False, text=True, capture_output=True)


def test_make_patch_and_ready_dry_run(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()

    _run(["git", "init"], repo_root)
    _run(["git", "config", "user.email", "test@example.com"], repo_root)
    _run(["git", "config", "user.name", "Test"], repo_root)

    (repo_root / "sample.txt").write_text("hello\n", encoding="utf-8")
    _run(["git", "add", "sample.txt"], repo_root)
    _run(["git", "commit", "-m", "init"], repo_root)

    guard = repo_root / "scripts" / "guards" / "mswea_gov_preflight_entry_v1_run_all.sh"
    guard.parent.mkdir(parents=True, exist_ok=True)
    guard.write_text("#!/usr/bin/env bash\necho ok\n", encoding="utf-8")
    guard.chmod(0o755)

    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    result = _run(
        [
            "python3",
            r"/Users/dylanyeh/Dev/GitStation/arboris-novel-gitstation/scripts/tools/mswea_factory_make_patch_and_ready_v1.py",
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

    assert result.returncode == 0, result.stdout + "\n" + result.stderr

    inbox = factory_root / "decision_inbox" / "seal_requests"
    assert inbox.exists()
    ready = list(inbox.glob("FACTORY-049-IMPL-001.ready.json"))
    assert len(ready) == 1
