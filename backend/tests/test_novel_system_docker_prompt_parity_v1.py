from __future__ import annotations

from pathlib import Path

from scripts.tools import check_novel_system_docker_prompt_parity_v1 as parity


REPO_ROOT = Path(__file__).resolve().parents[2]


def test_repo_prompt_root_inventory_detects_runtime_assets():
    prompt_locator = parity._load_json(REPO_ROOT / "docs/ssot/novel_system_runtime_prompt_locator_v1.json")

    inventory = parity._repo_prompt_root_inventory(prompt_locator)

    assert "backend/prompts/writing.md" in inventory["checked_paths"]
    assert "knowledge_hot_core/" in inventory["checked_paths"]
    assert inventory["missing_paths"] == []


def test_compose_mount_checks_require_prompt_and_hotcore_mounts():
    truth = parity._load_json(REPO_ROOT / "docs/ssot/novel_system_runtime_docker_truth_v1.json")

    checks = parity._compose_mount_checks(REPO_ROOT / "deploy/docker-compose.yml", truth)

    assert checks["missing_mounts"] == []


def test_required_runtime_paths_include_prompt_and_hotcore_contract():
    truth = parity._load_json(REPO_ROOT / "docs/ssot/novel_system_runtime_docker_truth_v1.json")

    required = parity._required_runtime_paths(truth)

    assert "/app/prompts" in required
    assert "/app/prompts/writing.md" in required
    assert "/app/knowledge_hot_core" in required
    assert "/app/knowledge_hot_core/knowledge_index.json" in required
