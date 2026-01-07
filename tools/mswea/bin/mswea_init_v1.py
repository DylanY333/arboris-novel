#!/usr/bin/env python3
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def _repo_root_from_script() -> Path:
    return Path(__file__).resolve().parents[3]


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, payload: dict) -> None:
    content = json.dumps(payload, indent=2, sort_keys=True)
    path.write_text(content + "\n", encoding="utf-8")


def _write_readme(path: Path) -> None:
    content = (
        "# MSWEA Project Config\n\n"
        "This directory stores local MSWEA project settings.\n\n"
        "## Usage\n"
        "- Run: `python3 tools/mswea/bin/mswea_init_v1.py --project-root .`\n"
        "- Review: `tools/mswea_project/mswea_project_config_v1.json`\n"
    )
    path.write_text(content, encoding="utf-8")


def _run_guard(repo_root: Path, relative_path: str) -> int:
    guard_path = repo_root / relative_path
    if not guard_path.exists():
        print(f"GUARD_NOT_FOUND={guard_path}")
        return 1
    result = subprocess.run([str(guard_path)], cwd=str(repo_root))
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize MSWEA project scaffold v1.")
    parser.add_argument("--project-root", required=True, help="Project root path")
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    repo_root = _repo_root_from_script()

    tools_project = project_root / "tools" / "mswea_project"
    config_path = tools_project / "mswea_project_config_v1.json"
    readme_path = tools_project / "README.md"

    artifacts_dir = project_root / "artifacts" / "mswea"
    docs_dir = project_root / "docs" / "mswea"

    _ensure_dir(tools_project)
    _ensure_dir(artifacts_dir)
    _ensure_dir(docs_dir)

    created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    payload = {
        "project_root": str(project_root),
        "canonical_mswea_root": str(project_root / "tools" / "mswea"),
        "legacy_harness_root": str(project_root / "tools" / "mini-swe-agent"),
        "created_at": created_at,
    }
    _write_json(config_path, payload)
    _write_readme(readme_path)

    print("Next steps:")
    print("- ./scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh")
    print("- ./scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh")

    guard_fail = False
    guard_fail |= _run_guard(repo_root, "scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh") != 0
    guard_fail |= _run_guard(repo_root, "scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh") != 0

    return 1 if guard_fail else 0


if __name__ == "__main__":
    sys.exit(main())
