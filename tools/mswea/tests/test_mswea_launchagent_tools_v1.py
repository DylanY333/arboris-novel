import os
import plistlib
import subprocess
from pathlib import Path


def test_launchagent_install_creates_plist(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    artifacts_root = tmp_path / "artifacts"
    repo_root.mkdir(parents=True)

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_weekly_install_launchagent_v1.py",
            "--repo-root",
            str(repo_root),
            "--artifacts-root",
            str(artifacts_root),
        ],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        check=True,
    )

    plist_path = artifacts_root / "mswea" / "schedule" / "launchagent" / "mswea_weekly_report_v1.plist"
    assert plist_path.exists()
    payload = plistlib.loads(plist_path.read_bytes())
    assert payload["ProgramArguments"][0] == "python3"
    assert payload["ProgramArguments"][1] == "scripts/tools/mswea_weekly_report_v1.py"

    output = result.stdout
    assert "launchctl load" in output
    assert "launchctl unload" in output


def test_launchagent_uninstall_removes_plist(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"
    plist_path = artifacts_root / "mswea" / "schedule" / "launchagent" / "mswea_weekly_report_v1.plist"
    plist_path.parent.mkdir(parents=True, exist_ok=True)
    plist_path.write_text("stub", encoding="utf-8")

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_weekly_uninstall_launchagent_v1.py",
            "--artifacts-root",
            str(artifacts_root),
        ],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        check=True,
    )

    assert not plist_path.exists()
    assert "launchctl unload" in result.stdout


def test_tools_do_not_invoke_launchctl() -> None:
    install_text = Path("scripts/tools/mswea_weekly_install_launchagent_v1.py").read_text(
        encoding="utf-8"
    )
    uninstall_text = Path("scripts/tools/mswea_weekly_uninstall_launchagent_v1.py").read_text(
        encoding="utf-8"
    )

    for text in (install_text, uninstall_text):
        assert "subprocess" not in text
        assert "os.system" not in text
