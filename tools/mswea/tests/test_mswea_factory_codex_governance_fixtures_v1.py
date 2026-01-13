import subprocess
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here] + list(here.parents):
        if (parent / "AGENTS.md").exists() and (parent / "scripts" / "guards").exists():
            return parent
    raise RuntimeError("repo root not found")


def _fixtures_root(repo_root: Path) -> Path:
    return repo_root / "tools" / "mswea" / "tests" / "fixtures" / "codex_governance"


def test_codex_governance_fixtures_pass() -> None:
    repo_root = _repo_root()
    fixtures_root = _fixtures_root(repo_root)
    taskcard_path = fixtures_root / "taskcard_ok.txt"
    diff_path = fixtures_root / "diff_ok.patch"
    output_path = fixtures_root / "output_ok.txt"

    guard_root = repo_root / "scripts" / "guards"
    guards = [
        (guard_root / "mswea_factory_080_codex_mode_guard_v1_run_all.sh", [taskcard_path], "POLICY_FACTORY_080_GOV_001=PASS"),
        (guard_root / "mswea_factory_081_forbidden_path_guard_v1_run_all.sh", [diff_path], "POLICY_FACTORY_081_GOV_001=PASS"),
        (guard_root / "mswea_factory_082_scope_lock_guard_v1_run_all.sh", [taskcard_path, diff_path], "POLICY_FACTORY_082_GOV_001=PASS"),
        (guard_root / "mswea_factory_083_output_contract_guard_v1_run_all.sh", [output_path], "POLICY_FACTORY_083_GOV_001=PASS"),
        (guard_root / "mswea_factory_084_registry_runtime_isolation_guard_v1_run_all.sh", [taskcard_path, diff_path], "POLICY_FACTORY_084_GOV_001=PASS"),
    ]

    for guard_path, args, policy_line in guards:
        result = _run(["bash", str(guard_path), *[str(arg) for arg in args]], repo_root)
        assert result.returncode == 0, f"{guard_path} failed: {result.stdout}\n{result.stderr}"
        assert policy_line in result.stdout


def test_codex_governance_forbidden_path_fails() -> None:
    repo_root = _repo_root()
    fixtures_root = _fixtures_root(repo_root)
    diff_path = fixtures_root / "diff_forbidden.patch"
    guard_path = repo_root / "scripts" / "guards" / "mswea_factory_081_forbidden_path_guard_v1_run_all.sh"

    result = _run(["bash", str(guard_path), str(diff_path)], repo_root)
    assert result.returncode != 0
    assert "POLICY_FACTORY_081_GOV_001=FAIL" in result.stdout
    assert "FORBIDDEN_PATH=" in result.stdout
