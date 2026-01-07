import subprocess
import sys
from pathlib import Path


def _run_gen(repo_root: Path, task_id: str, out_path: Path, force=False):
    script = repo_root / "scripts" / "tools" / "mswea_guard_template_gen_v1.py"
    cmd = [sys.executable, str(script), "--task-id", task_id, "--out", str(out_path)]
    if force:
        cmd.append("--force")
    return subprocess.run(cmd, capture_output=True, text=True, cwd=str(repo_root))


def test_guard_template_generator_basic(tmp_path):
    repo_root = Path(__file__).resolve().parents[3]
    out_path = tmp_path / "guard.sh"

    result = _run_gen(repo_root, "MSWEA-TEST-001", out_path)
    assert result.returncode == 0
    content = out_path.read_text(encoding="utf-8")
    assert "#!/usr/bin/env bash" in content
    assert "set -euo pipefail" in content
    assert "TASK_ID=MSWEA-TEST-001" in content
    assert "POLICY_MSWEA_TEST_001=PASS" in content


def test_guard_template_generator_refuses_overwrite(tmp_path):
    repo_root = Path(__file__).resolve().parents[3]
    out_path = tmp_path / "guard.sh"
    out_path.write_text("existing", encoding="utf-8")

    result = _run_gen(repo_root, "MSWEA-TEST-002", out_path)
    assert result.returncode != 0

    result_force = _run_gen(repo_root, "MSWEA-TEST-002", out_path, force=True)
    assert result_force.returncode == 0


def test_guard_template_generator_deterministic(tmp_path):
    repo_root = Path(__file__).resolve().parents[3]
    out_a = tmp_path / "guard_a.sh"
    out_b = tmp_path / "guard_b.sh"

    _run_gen(repo_root, "MSWEA-TEST-003", out_a)
    _run_gen(repo_root, "MSWEA-TEST-003", out_b)

    assert out_a.read_text(encoding="utf-8") == out_b.read_text(encoding="utf-8")
