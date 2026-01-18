import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIB_PATH = ROOT / "scripts/guards/_lib/factory_guard_common_v1.sh"


def run_strict_count(porcelain: str, ignores: list[str]) -> int:
    args = ["bash", "-c", f"source '{LIB_PATH}'; factory_status_strict_count --stdin \"$@\"", "bash"]
    for ignore in ignores:
        args.extend(["--ignore", ignore])
    result = subprocess.run(
        args,
        input=porcelain,
        text=True,
        capture_output=True,
        check=True,
    )
    return int(result.stdout.strip())


def test_strict_count_ignores_snapshot_dir():
    porcelain = " M docs/alpha.txt\n?? data/snapshots/seed.json\n"
    count = run_strict_count(porcelain, ["data/snapshots/"])
    assert count == 1


def test_strict_count_ignores_tracked_snapshot_file():
    porcelain = " M data/snapshots/seed.json\n"
    count = run_strict_count(porcelain, ["data/snapshots/"])
    assert count == 0
