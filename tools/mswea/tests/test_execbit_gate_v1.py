from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]


def _mode_is_executable(mode: str) -> bool:
    cmd = (
        "source scripts/guards/_lib/factory_guard_common_v1.sh; "
        f"factory_mode_is_executable '{mode}'"
    )
    result = subprocess.run(["bash", "-c", cmd], cwd=ROOT, check=False)
    return result.returncode == 0


def _evaluate_staged_modes(staged_paths, mode_map):
    failing = []
    for path in staged_paths:
        if not (path.startswith("scripts/guards/") and path.endswith(".sh")):
            continue
        mode = mode_map.get(path, "")
        if not mode or not _mode_is_executable(mode):
            failing.append(path)
    return failing


def test_mode_is_executable_true():
    assert _mode_is_executable("100755") is True


def test_mode_is_executable_false():
    assert _mode_is_executable("100644") is False


def test_staged_list_mode_evaluation():
    staged = [
        "scripts/guards/mswea_ok.sh",
        "scripts/guards/mswea_bad.sh",
        "docs/irrelevant.md",
    ]
    modes = {
        "scripts/guards/mswea_ok.sh": "100755",
        "scripts/guards/mswea_bad.sh": "100644",
    }
    assert _evaluate_staged_modes(staged, modes) == ["scripts/guards/mswea_bad.sh"]
