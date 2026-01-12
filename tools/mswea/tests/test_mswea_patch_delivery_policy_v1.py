import subprocess
from pathlib import Path


def _run(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_patch_delivery_policy_v1.py",
            "--patch-path",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_patch_delivery_accepts_format_patch(tmp_path: Path) -> None:
    patch_path = tmp_path / "demo.format.patch"
    patch_path.write_text("patch\n", encoding="utf-8")
    result = _run(patch_path)
    assert result.returncode == 0
    assert "RESULT=ACCEPT" in result.stdout


def test_patch_delivery_rejects_cached_patch(tmp_path: Path) -> None:
    patch_path = tmp_path / "demo.cached.patch"
    patch_path.write_text("patch\n", encoding="utf-8")
    result = _run(patch_path)
    assert result.returncode == 1
    assert "REASON_CODE=patch_not_format_patch" in result.stdout
