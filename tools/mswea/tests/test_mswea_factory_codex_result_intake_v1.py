import json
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


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_guard(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    path.chmod(0o755)


def _write_stub_guards(guards_root: Path, forbidden_fail: bool) -> None:
    guard_map = {
        "mode": "mswea_factory_080_codex_mode_guard_v1_run_all.sh",
        "forbidden_path": "mswea_factory_081_forbidden_path_guard_v1_run_all.sh",
        "scope_lock": "mswea_factory_082_scope_lock_guard_v1_run_all.sh",
        "output_contract": "mswea_factory_083_output_contract_guard_v1_run_all.sh",
        "registry_isolation": "mswea_factory_084_registry_runtime_isolation_guard_v1_run_all.sh",
        "governance_batch": "mswea_factory_088_impl_001_v1_run_all.sh",
    }
    for key, name in guard_map.items():
        guard_path = guards_root / name
        if key == "forbidden_path" and forbidden_fail:
            content = "#!/usr/bin/env bash\n" 'echo "FORBIDDEN_PATH=stubbed"\n' "exit 1\n"
        else:
            content = "#!/usr/bin/env bash\n" "echo \"GUARD_OK=1\"\n" "exit 0\n"
        _write_guard(guard_path, content)


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_codex_result_intake_pass(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_codex_result_intake_v1.py"

    factory_root = tmp_path / "factory"
    guards_root = tmp_path / "guards-pass"
    _write_stub_guards(guards_root, forbidden_fail=False)

    taskcard_path = factory_root / "inputs" / "taskcard.txt"
    diff_path = factory_root / "artifacts" / "diffs" / "diff_ok.patch"
    output_path = factory_root / "artifacts" / "outputs" / "output_ok.txt"
    _write_text(taskcard_path, "taskcard ok\n")
    _write_text(
        diff_path,
        "diff --git a/README.md b/README.md\n"
        "index 1111111..2222222 100644\n"
        "--- a/README.md\n"
        "+++ b/README.md\n"
        "@@ -1 +1 @@\n"
        "-old\n"
        "+new\n",
    )
    _write_text(output_path, "codex output ok\n")

    result_path = factory_root / "decision_inbox" / "codex_results" / "job-pass.result.json"
    _write_json(
        result_path,
        {
            "job_id": "job-pass",
            "task_id": "FACTORY-091-IMPL-001",
            "taskcard_path": str(taskcard_path),
            "diff_path": str(diff_path),
            "codex_output_path": str(output_path),
        },
    )

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
            "--guards-root",
            str(guards_root),
        ],
        repo_root,
    )

    out_path = factory_root / "decision_outbox" / "codex_results_pass" / "job-pass.result.json"
    assert result.returncode == 0
    assert out_path.exists()
    payload = json.loads(out_path.read_text(encoding="utf-8"))
    assert payload["intake_status"] == "PASS"
    assert payload["reason_code"] == "OK"

    assert not (factory_root / "decision_inbox" / "seal_requests").exists()
    assert not (factory_root / "decision_outbox" / "seal_requests").exists()
    assert not list(factory_root.rglob("*.ready.json"))


def test_codex_result_intake_forbidden_diff(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_codex_result_intake_v1.py"

    factory_root = tmp_path / "factory"
    guards_root = tmp_path / "guards-fail"
    _write_stub_guards(guards_root, forbidden_fail=True)

    taskcard_path = factory_root / "inputs" / "taskcard.txt"
    diff_path = factory_root / "artifacts" / "diffs" / "diff_forbidden.patch"
    output_path = factory_root / "artifacts" / "outputs" / "output_ok.txt"
    _write_text(taskcard_path, "taskcard ok\n")
    _write_text(
        diff_path,
        "diff --git a/README.md b/README.md\n"
        "index 1111111..2222222 100644\n"
        "--- a/README.md\n"
        "+++ b/README.md\n"
        "@@ -1 +1 @@\n"
        "-old\n"
        "+new\n",
    )
    _write_text(output_path, "codex output ok\n")

    result_path = factory_root / "decision_inbox" / "codex_results" / "job-fail.result.json"
    _write_json(
        result_path,
        {
            "job_id": "job-fail",
            "task_id": "FACTORY-091-IMPL-001",
            "taskcard_path": str(taskcard_path),
            "diff_path": str(diff_path),
            "codex_output_path": str(output_path),
        },
    )

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
            "--guards-root",
            str(guards_root),
        ],
        repo_root,
    )

    out_path = factory_root / "decision_outbox" / "codex_results_fail" / "job-fail.result.json"
    assert result.returncode != 0
    assert out_path.exists()
    payload = json.loads(out_path.read_text(encoding="utf-8"))
    assert payload["intake_status"] == "FAIL"
    assert payload["reason_code"] == "forbidden_path"

    assert not (factory_root / "decision_inbox" / "seal_requests").exists()
    assert not (factory_root / "decision_outbox" / "seal_requests").exists()
    assert not list(factory_root.rglob("*.ready.json"))


def test_codex_result_intake_guard_missing(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_codex_result_intake_v1.py"

    factory_root = tmp_path / "factory"
    guards_root = tmp_path / "guards-missing"

    taskcard_path = factory_root / "inputs" / "taskcard.txt"
    diff_path = factory_root / "artifacts" / "diffs" / "diff_ok.patch"
    output_path = factory_root / "artifacts" / "outputs" / "output_ok.txt"
    _write_text(taskcard_path, "taskcard ok\n")
    _write_text(
        diff_path,
        "diff --git a/README.md b/README.md\n"
        "index 1111111..2222222 100644\n"
        "--- a/README.md\n"
        "+++ b/README.md\n"
        "@@ -1 +1 @@\n"
        "-old\n"
        "+new\n",
    )
    _write_text(output_path, "codex output ok\n")

    result_path = factory_root / "decision_inbox" / "codex_results" / "job-missing.result.json"
    _write_json(
        result_path,
        {
            "job_id": "job-missing",
            "task_id": "FACTORY-091-IMPL-001",
            "taskcard_path": str(taskcard_path),
            "diff_path": str(diff_path),
            "codex_output_path": str(output_path),
        },
    )

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
            "--guards-root",
            str(guards_root),
        ],
        repo_root,
    )

    out_path = factory_root / "decision_outbox" / "codex_results_fail" / "job-missing.result.json"
    assert result.returncode != 0
    assert out_path.exists()
    payload = json.loads(out_path.read_text(encoding="utf-8"))
    assert payload["intake_status"] == "FAIL"
    assert payload["reason_code"] == "guard_missing"
