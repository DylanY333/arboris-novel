from pathlib import Path


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here] + list(here.parents):
        if (parent / "AGENTS.md").exists() and (parent / "scripts" / "guards").exists():
            return parent
    raise RuntimeError("repo root not found")


def test_codex_governance_guards_bash_compat() -> None:
    repo_root = _repo_root()
    guard_root = repo_root / "scripts" / "guards"
    guard_paths = [
        guard_root / "mswea_factory_080_codex_mode_guard_v1_run_all.sh",
        guard_root / "mswea_factory_081_forbidden_path_guard_v1_run_all.sh",
        guard_root / "mswea_factory_082_scope_lock_guard_v1_run_all.sh",
        guard_root / "mswea_factory_083_output_contract_guard_v1_run_all.sh",
        guard_root / "mswea_factory_084_registry_runtime_isolation_guard_v1_run_all.sh",
    ]
    forbidden_tokens = ["declare -A", "local -A"]

    for guard_path in guard_paths:
        contents = guard_path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in contents, f"{token} found in {guard_path}"
