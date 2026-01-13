#!/usr/bin/env python3
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def _print_status(result: str, reason_code: str, repo_input_path: str, factory_output_path: str) -> None:
    print(f"RESULT={result}")
    print(f"REASON_CODE={reason_code}")
    print(f"REPO_INPUT_PATH={repo_input_path}")
    print(f"FACTORY_OUTPUT_PATH={factory_output_path}")


def _load_repo_registry(repo_root: Path) -> tuple[Path | None, dict | None, str | None]:
    primary = repo_root / "task_registry" / "overall_task_map_v2.json"
    fallback = repo_root / "task_registry" / "task_map_v1.json"

    if primary.exists():
        try:
            return primary, json.loads(primary.read_text(encoding="utf-8")), None
        except json.JSONDecodeError:
            return primary, None, "REPO_TASK_REGISTRY_INVALID"
    if fallback.exists():
        try:
            return fallback, json.loads(fallback.read_text(encoding="utf-8")), None
        except json.JSONDecodeError:
            return fallback, None, "REPO_TASK_REGISTRY_INVALID"

    return None, None, "REPO_TASK_REGISTRY_MISSING"


def _build_runtime_payload(repo_payload: dict) -> dict:
    payload: dict = {}
    payload["schema"] = repo_payload.get("schema") or "mswea_task_map_v1"
    payload["source"] = "factory_runtime"
    payload["derived_from_repo_tag"] = (
        repo_payload.get("generated_from_tag")
        or repo_payload.get("derived_from_repo_tag")
        or ""
    )
    payload["last_synced"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    exec_policy: dict = {}
    if isinstance(repo_payload.get("execution_policy"), dict):
        exec_policy.update(repo_payload["execution_policy"])
    if "executable" not in exec_policy:
        if "executable" in repo_payload:
            exec_policy["executable"] = bool(repo_payload["executable"])
        else:
            exec_policy["executable"] = False
    exec_policy["trigger_factory"] = True
    payload["execution_policy"] = exec_policy

    if "tracks" in repo_payload:
        payload["tracks"] = repo_payload.get("tracks")
    elif "tasks" in repo_payload:
        payload["tasks"] = repo_payload.get("tasks")
    else:
        payload["tasks"] = []

    if "notes" in repo_payload:
        payload["notes"] = repo_payload["notes"]

    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync repo task registry into factory runtime view.")
    parser.add_argument("--factory-root", required=True, help="Path to factory root.")
    parser.add_argument("--repo-root", default=None, help="Optional repo root override.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve() if args.repo_root else Path.cwd().resolve()
    factory_root = Path(args.factory_root).resolve()
    output_path = factory_root / "task_registry" / "overall_task_map_v2.json"

    repo_input_path, repo_payload, error_code = _load_repo_registry(repo_root)
    if repo_payload is None:
        repo_path_str = str(repo_input_path) if repo_input_path else ""
        _print_status("FAIL", error_code or "REPO_TASK_REGISTRY_MISSING", repo_path_str, str(output_path))
        return 2 if error_code == "REPO_TASK_REGISTRY_MISSING" else 1

    runtime_payload = _build_runtime_payload(repo_payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(runtime_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    _print_status("PASS", "SYNCED", str(repo_input_path), str(output_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
