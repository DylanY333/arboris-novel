import hashlib
import os
import subprocess
import sys
from pathlib import Path


def _run_export(repo_root: Path, source: Path, out: Path, version=None, force=False):
    script = repo_root / "scripts" / "tools" / "mswea_export_v1.py"
    cmd = [sys.executable, str(script), "--source", str(source), "--out", str(out)]
    if version:
        cmd.extend(["--version", version])
    if force:
        cmd.append("--force")
    return subprocess.run(cmd, capture_output=True, text=True, cwd=str(repo_root))


def _collect_files(root: Path):
    files = []
    for path in root.rglob("*"):
        if path.is_file():
            files.append(path.relative_to(root).as_posix())
    return sorted(files)


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def test_mswea_export_copies_dist_tree(tmp_path):
    repo_root = Path(__file__).resolve().parents[3]
    source = repo_root / "tools" / "mswea_dist"
    out = tmp_path / "out"

    result = _run_export(repo_root, source, out, version="vnext-0.1")
    assert result.returncode == 0

    assert (out / "VERSION").is_file()
    assert (out / "README.md").is_file()
    assert (out / "docs" / "standards" / "README.md").is_file()
    assert not (out / ".git").exists()
    assert (out / "EXPORT_VERSION.txt").read_text(encoding="utf-8") == "vnext-0.1\n"


def test_mswea_export_overwrite_behavior(tmp_path):
    repo_root = Path(__file__).resolve().parents[3]
    source = repo_root / "tools" / "mswea_dist"
    out = tmp_path / "out"
    out.mkdir()
    (out / "seed.txt").write_text("seed", encoding="utf-8")

    result = _run_export(repo_root, source, out)
    assert result.returncode != 0

    result_force = _run_export(repo_root, source, out, force=True)
    assert result_force.returncode == 0
    assert not (out / "seed.txt").exists()


def test_mswea_export_deterministic_and_permissions(tmp_path):
    repo_root = Path(__file__).resolve().parents[3]
    source = repo_root / "tools" / "mswea_dist"
    out_a = tmp_path / "out_a"
    out_b = tmp_path / "out_b"

    result_a = _run_export(repo_root, source, out_a)
    result_b = _run_export(repo_root, source, out_b)

    assert result_a.returncode == 0
    assert result_b.returncode == 0

    files_a = _collect_files(out_a)
    files_b = _collect_files(out_b)
    assert files_a == files_b

    for rel in files_a:
        path_a = out_a / rel
        path_b = out_b / rel
        assert _hash_file(path_a) == _hash_file(path_b)

    source_guard = source / "guards" / "mswea_dist_001_v1_run_all.sh"
    if source_guard.exists():
        out_guard = out_a / "guards" / "mswea_dist_001_v1_run_all.sh"
        assert out_guard.exists()
        assert os.access(out_guard, os.X_OK) == os.access(source_guard, os.X_OK)
