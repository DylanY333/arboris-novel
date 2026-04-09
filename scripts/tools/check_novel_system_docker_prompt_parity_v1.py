from __future__ import annotations

import argparse
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_COMPOSE = REPO_ROOT / "deploy/docker-compose.yml"
DEFAULT_TRUTH = REPO_ROOT / "docs/ssot/novel_system_runtime_docker_truth_v1.json"
DEFAULT_PROMPT_LOCATOR = REPO_ROOT / "docs/ssot/novel_system_runtime_prompt_locator_v1.json"


def _utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _run(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    run_env = os.environ.copy()
    if env:
        run_env.update(env)
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False, env=run_env)


def _repo_prompt_root_inventory(prompt_locator: dict[str, Any]) -> dict[str, Any]:
    runtime_assets = []
    missing_assets = []
    for asset in prompt_locator.get("runtime_assets", []):
        source_path = asset.get("source_path")
        source_root = asset.get("source_root")
        target = source_path or source_root
        if not target:
            continue
        runtime_assets.append(target)
        if not (REPO_ROOT / target).exists():
            missing_assets.append(target)
    for ref_asset in prompt_locator.get("reference_only_assets", []):
        source_root = ref_asset.get("source_root")
        if source_root:
            runtime_assets.append(source_root)
            if not (REPO_ROOT / source_root).exists():
                missing_assets.append(source_root)
    return {
        "checked_paths": sorted(dict.fromkeys(runtime_assets)),
        "missing_paths": sorted(dict.fromkeys(missing_assets)),
    }


def _compose_services(compose_file: Path) -> dict[str, Any]:
    completed = _run(
        ["docker", "compose", "-f", str(compose_file), "config", "--services"],
        cwd=REPO_ROOT,
        env={
            "SECRET_KEY": os.environ.get("SECRET_KEY", "novel-system-convergence-secret"),
            "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY", ""),
        },
    )
    services = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
    return {
        "cmd": "docker compose config --services",
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "services": services,
    }


def _required_runtime_paths(truth: dict[str, Any]) -> set[str]:
    return {
        truth["prompt_root_contract"],
        f"{truth['prompt_root_contract']}/writing.md",
        truth["hotcore_root_contract"],
        f"{truth['hotcore_root_contract']}/knowledge_index.json",
    }


def _image_inventory(image_name: str) -> dict[str, Any]:
    inspect = _run(["docker", "image", "inspect", image_name])
    if inspect.returncode != 0:
        return {
            "image_name": image_name,
            "available": False,
            "stdout": inspect.stdout,
            "stderr": inspect.stderr,
            "paths_present": [],
        }
    probe = _run(
        [
            "docker",
            "run",
            "--rm",
            "--entrypoint",
            "sh",
            image_name,
            "-c",
            "for p in /app/prompts /app/prompts/writing.md /app/knowledge_hot_core /app/knowledge_hot_core/knowledge_index.json; do if [ -e \"$p\" ]; then echo PRESENT:$p; else echo MISSING:$p; fi; done",
        ]
    )
    lines = [line.strip() for line in probe.stdout.splitlines() if line.strip()]
    present = [line.split(":", 1)[1] for line in lines if line.startswith("PRESENT:")]
    missing = [line.split(":", 1)[1] for line in lines if line.startswith("MISSING:")]
    return {
        "image_name": image_name,
        "available": True,
        "stdout": probe.stdout,
        "stderr": probe.stderr,
        "paths_present": present,
        "paths_missing": missing,
    }


def _container_inventory(compose_file: Path) -> dict[str, Any]:
    probe = _run(
        [
            "docker",
            "compose",
            "-f",
            str(compose_file),
            "run",
            "--rm",
            "--no-deps",
            "--entrypoint",
            "sh",
            "app",
            "-c",
            "for p in /app/prompts /app/prompts/writing.md /app/knowledge_hot_core /app/knowledge_hot_core/knowledge_index.json; do if [ -e \"$p\" ]; then echo PRESENT:$p; else echo MISSING:$p; fi; done",
        ],
        cwd=REPO_ROOT,
        env={
            "SECRET_KEY": os.environ.get("SECRET_KEY", "novel-system-convergence-secret"),
            "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY", ""),
        },
    )
    lines = [line.strip() for line in probe.stdout.splitlines() if line.strip()]
    present = [line.split(":", 1)[1] for line in lines if line.startswith("PRESENT:")]
    missing = [line.split(":", 1)[1] for line in lines if line.startswith("MISSING:")]
    return {
        "returncode": probe.returncode,
        "stdout": probe.stdout,
        "stderr": probe.stderr,
        "paths_present": present,
        "paths_missing": missing,
    }


def _compose_mount_checks(compose_file: Path, truth: dict[str, Any]) -> dict[str, Any]:
    content = compose_file.read_text()
    missing = [mount for mount in truth.get("mounted_repo_paths", []) if mount not in content]
    return {
        "expected_mounts": truth.get("mounted_repo_paths", []),
        "missing_mounts": missing,
    }


def build_report(compose_file: Path, truth_json: Path, prompt_locator_path: Path, image_name: str | None) -> dict[str, Any]:
    truth = _load_json(truth_json)
    prompt_locator = _load_json(prompt_locator_path)
    compose_services = _compose_services(compose_file)
    repo_inventory = _repo_prompt_root_inventory(prompt_locator)
    mount_checks = _compose_mount_checks(compose_file, truth)
    image_inventory = _image_inventory(image_name) if image_name else None
    container_inventory = _container_inventory(compose_file)

    services_match = sorted(compose_services["services"]) == sorted(truth["default_services"])
    repo_paths_ok = not repo_inventory["missing_paths"]
    mounts_ok = not mount_checks["missing_mounts"]
    required_runtime_paths = _required_runtime_paths(truth)
    container_ok = (
        container_inventory["returncode"] == 0
        and required_runtime_paths.issubset(set(container_inventory["paths_present"]))
    )
    image_ok = True
    if image_inventory is not None:
        image_ok = image_inventory["available"] and required_runtime_paths.issubset(set(image_inventory["paths_present"]))

    result = "PASS" if all([services_match, repo_paths_ok, mounts_ok, container_ok, image_ok]) else "FAIL"
    return {
        "schema": "novel_system_docker_prompt_parity_report_v1",
        "generated_at_utc": _utcnow(),
        "result": result,
        "checks": {
            "compose_default_services_match_truth": services_match,
            "repo_prompt_roots_exist": repo_paths_ok,
            "compose_mounts_match_truth": mounts_ok,
            "container_inventory_match_truth": container_ok,
            "image_inventory_match_truth": image_ok,
        },
        "compose_services": compose_services,
        "repo_inventory": repo_inventory,
        "compose_mount_checks": mount_checks,
        "container_inventory": container_inventory,
        "image_inventory": image_inventory,
        "truth": truth,
    }


def _markdown(report: dict[str, Any]) -> str:
    image_status = report["checks"]["image_inventory_match_truth"]
    return "\n".join(
        [
            "# Novel System Docker Prompt Parity Report v1",
            "",
            f"- result: `{report['result']}`",
            f"- compose_default_services_match_truth: `{report['checks']['compose_default_services_match_truth']}`",
            f"- repo_prompt_roots_exist: `{report['checks']['repo_prompt_roots_exist']}`",
            f"- compose_mounts_match_truth: `{report['checks']['compose_mounts_match_truth']}`",
            f"- container_inventory_match_truth: `{report['checks']['container_inventory_match_truth']}`",
            f"- image_inventory_match_truth: `{image_status}`",
            "",
            "## Services",
            *[f"- `{service}`" for service in report["compose_services"]["services"]],
            "",
            "## Missing Repo Paths",
            *([f"- `{path}`" for path in report["repo_inventory"]["missing_paths"]] or ["- none"]),
            "",
            "## Missing Mounts",
            *([f"- `{path}`" for path in report["compose_mount_checks"]["missing_mounts"]] or ["- none"]),
            "",
        ]
    ) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Novel System Docker/runtime prompt parity.")
    parser.add_argument("--compose-file", type=Path, default=DEFAULT_COMPOSE)
    parser.add_argument("--truth-json", type=Path, default=DEFAULT_TRUTH)
    parser.add_argument("--prompt-locator", type=Path, default=DEFAULT_PROMPT_LOCATOR)
    parser.add_argument("--image-name", default=None)
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--out-md", type=Path)
    args = parser.parse_args()

    report = build_report(args.compose_file, args.truth_json, args.prompt_locator, args.image_name)

    if args.out_json:
        args.out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    if args.out_md:
        args.out_md.write_text(_markdown(report))
    if not args.out_json and not args.out_md:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
