from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REGISTRY = REPO_ROOT / "docs/ssot/novel_system_module_registry_active_v1.json"
DEFAULT_PROMPT_LOCATOR = REPO_ROOT / "docs/ssot/novel_system_runtime_prompt_locator_v1.json"


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text())
    active_registry_path = payload.get("active_registry_path") if isinstance(payload, dict) else None
    if active_registry_path:
        registry_path = Path(active_registry_path)
        if not registry_path.is_absolute():
            registry_path = REPO_ROOT / active_registry_path
        return json.loads(registry_path.read_text())
    return payload


def _normalize(value: str) -> str:
    return "".join(ch for ch in value.lower() if ch.isalnum())


def _module_aliases(module: dict[str, Any]) -> set[str]:
    return {
        module.get("module_id", ""),
        module.get("display_name", ""),
        module.get("module_name", ""),
        module.get("module_id", "").removeprefix("ns."),
    }


def _normalize_alias_rows(registry: dict[str, Any]) -> dict[str, str]:
    alias_rows = registry.get("alias_rows", [])
    normalized: dict[str, str] = {}
    for row in alias_rows:
        from_value = row.get("from")
        to_value = row.get("to")
        if isinstance(from_value, str) and isinstance(to_value, str):
            normalized[_normalize(from_value)] = to_value
            normalized[_normalize(from_value.removeprefix("ns."))] = to_value
    return normalized


def _resolve_module(modules: list[dict[str, Any]], query: str, alias_map: dict[str, str] | None = None) -> dict[str, Any]:
    normalized_query = _normalize(query)
    if alias_map and normalized_query in alias_map:
        return _resolve_module(modules, alias_map[normalized_query], alias_map=None)
    for module in modules:
        aliases = _module_aliases(module)
        if normalized_query in {_normalize(alias) for alias in aliases if alias}:
            return module
    raise SystemExit(f"Module not found: {query}")


def _resolve_prompt_assets(
    module: dict[str, Any], prompt_locator: dict[str, Any], repo_root: Path
) -> list[dict[str, Any]]:
    runtime_assets = {
        asset["asset_id"]: asset for asset in prompt_locator.get("runtime_assets", [])
    }
    locator_runtime_assets = prompt_locator.get("runtime_assets", [])
    resolved_assets: list[dict[str, Any]] = []
    for asset in module.get("prompt_assets", []):
        asset_id = asset.get("asset_id")
        if asset_id in runtime_assets:
            locator_asset = runtime_assets[asset_id]
            resolved_path = locator_asset.get("source_path") or locator_asset.get("source_root")
            resolved_assets.append(
                {
                    "asset_id": asset_id,
                    "kind": asset.get("kind") or locator_asset.get("kind"),
                    "module_source_path": asset.get("source_path"),
                    "resolved_source_path": resolved_path,
                    "resolved_source_paths": [resolved_path] if resolved_path else [],
                    "exists": bool(resolved_path and (repo_root / resolved_path).exists()),
                    "consumed_from": asset.get("consumed_from"),
                    "consumed_via": locator_asset.get("consumed_via"),
                }
            )
            continue

        if asset.get("kind") == "runtime_prompt_blueprint_set":
            for locator_asset in locator_runtime_assets:
                if locator_asset.get("kind") != "runtime_prompt_blueprint":
                    continue
                resolved_path = locator_asset.get("source_path")
                resolved_assets.append(
                    {
                        "asset_id": locator_asset["asset_id"],
                        "source_asset_id": asset_id,
                        "kind": locator_asset.get("kind"),
                        "module_source_path": asset.get("source_index"),
                        "resolved_source_path": resolved_path,
                        "resolved_source_paths": [resolved_path] if resolved_path else [],
                        "exists": bool(resolved_path and (repo_root / resolved_path).exists()),
                        "consumed_from": asset.get("consumed_from"),
                        "consumed_via": locator_asset.get("consumed_via"),
                    }
                )
            continue

        if asset.get("source_paths"):
            resolved_paths = [path for path in asset.get("source_paths", []) if isinstance(path, str)]
            resolved_assets.append(
                {
                    "asset_id": asset_id,
                    "kind": asset.get("kind"),
                    "module_source_path": asset.get("source_index"),
                    "resolved_source_path": resolved_paths[0] if resolved_paths else None,
                    "resolved_source_paths": resolved_paths,
                    "exists": bool(resolved_paths) and all((repo_root / path).exists() for path in resolved_paths),
                    "consumed_from": asset.get("consumed_from"),
                    "consumed_via": None,
                }
            )
            continue

        resolved_path = asset.get("source_path") or asset.get("source_root") or asset.get("runtime_root")
        resolved_assets.append(
            {
                "asset_id": asset_id,
                "kind": asset.get("kind"),
                "module_source_path": asset.get("source_path") or asset.get("source_index"),
                "resolved_source_path": resolved_path,
                "resolved_source_paths": [resolved_path] if resolved_path else [],
                "exists": bool(resolved_path and (repo_root / resolved_path).exists()),
                "consumed_from": asset.get("consumed_from"),
                "consumed_via": None,
            }
        )
    return resolved_assets


def _missing_paths(paths: list[str], repo_root: Path) -> list[str]:
    missing: list[str] = []
    for path in paths:
        if not (repo_root / path).exists():
            missing.append(path)
    return missing


def _match_bonus(query: str, candidate: str) -> tuple[int, str] | None:
    normalized_query = query.strip().lstrip("./")
    normalized_candidate = candidate.strip().lstrip("./")
    if not normalized_query or not normalized_candidate:
        return None

    if normalized_candidate.endswith("/"):
        base = normalized_candidate.rstrip("/")
        if normalized_query == base or normalized_query.startswith(f"{base}/"):
            return (9, "prefix")
        return None

    if normalized_query == normalized_candidate:
        return (10, "exact")
    if normalized_query.startswith(f"{normalized_candidate}/"):
        return (8, "prefix")
    if normalized_candidate in normalized_query or normalized_query in normalized_candidate:
        return (4, "substring")
    return None


def _path_candidates(
    module: dict[str, Any], resolved_prompt_assets: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for field_name in ("owner_paths", "runtime_paths", "public_contracts", "ui_surfaces", "tests"):
        for path in module.get(field_name, []):
            if isinstance(path, str):
                candidates.append({"field": field_name, "path": path})
    for asset in resolved_prompt_assets:
        for path in asset.get("resolved_source_paths", []):
            if isinstance(path, str):
                candidates.append(
                    {
                        "field": "resolved_prompt_assets",
                        "path": path,
                        "asset_id": asset.get("asset_id"),
                    }
                )
    return candidates


def _path_field_weight(field_name: str) -> int:
    return {
        "owner_paths": 100,
        "runtime_paths": 80,
        "ui_surfaces": 70,
        "public_contracts": 60,
        "tests": 50,
        "resolved_prompt_assets": 40,
    }.get(field_name, 0)


def _resolve_module_by_path(
    *,
    registry: dict[str, Any],
    prompt_locator: dict[str, Any],
    path_query: str,
    repo_root: Path,
) -> tuple[dict[str, Any], dict[str, Any]]:
    best_match: dict[str, Any] | None = None
    other_matches: list[dict[str, Any]] = []

    for module in registry.get("modules", []):
        resolved_assets = _resolve_prompt_assets(module, prompt_locator, repo_root)
        module_best: dict[str, Any] | None = None
        for candidate in _path_candidates(module, resolved_assets):
            bonus = _match_bonus(path_query, candidate["path"])
            if bonus is None:
                continue
            match_score = _path_field_weight(candidate["field"]) + bonus[0]
            match = {
                "module_id": module["module_id"],
                "display_name": module.get("display_name") or module.get("module_name"),
                "matched_field": candidate["field"],
                "matched_path": candidate["path"],
                "match_kind": bonus[1],
                "match_score": match_score,
            }
            if candidate.get("asset_id"):
                match["asset_id"] = candidate["asset_id"]
            if module_best is None or match_score > module_best["match_score"]:
                module_best = match
        if module_best is None:
            continue
        if best_match is None or module_best["match_score"] > best_match["match_score"]:
            if best_match is not None:
                other_matches.append(best_match)
            best_match = module_best
        else:
            other_matches.append(module_best)

    if best_match is None:
        raise SystemExit(f"Path not found in module registry: {path_query}")

    other_matches.sort(key=lambda item: item["match_score"], reverse=True)
    module = _resolve_module(
        registry.get("modules", []),
        best_match["module_id"],
        alias_map=_normalize_alias_rows(registry),
    )
    return module, {
        "query": path_query,
        "matched_field": best_match["matched_field"],
        "matched_path": best_match["matched_path"],
        "match_kind": best_match["match_kind"],
        "match_score": best_match["match_score"],
        "asset_id": best_match.get("asset_id"),
        "also_matched_modules": other_matches[:5],
    }


def build_module_payload(
    *,
    registry: dict[str, Any],
    prompt_locator: dict[str, Any],
    module_query: str | None,
    path_query: str | None,
    repo_root: Path,
) -> dict[str, Any]:
    modules = registry.get("modules", [])
    alias_map = _normalize_alias_rows(registry)
    path_lookup: dict[str, Any] | None = None
    if path_query:
        module, path_lookup = _resolve_module_by_path(
            registry=registry,
            prompt_locator=prompt_locator,
            path_query=path_query,
            repo_root=repo_root,
        )
    else:
        if not module_query:
            raise SystemExit("--module or --path is required unless --list is used")
        module = _resolve_module(modules, module_query, alias_map=alias_map)

    runtime_paths = module.get("runtime_paths", [])
    owner_paths = module.get("owner_paths", [])
    public_contracts = module.get("public_contracts", module.get("public_contract_refs", []))
    ui_surfaces = module.get("ui_surfaces", [])
    tests = module.get("tests", module.get("test_refs", []))
    payload = {
        "module_id": module["module_id"],
        "display_name": module.get("display_name") or module.get("module_name"),
        "bounded_context": module.get("bounded_context"),
        "purpose": module.get("purpose"),
        "runtime_tier": module.get("runtime_tier"),
        "runtime_truth_status": module.get("runtime_truth_status"),
        "default_index_profile": registry.get("index_substrate", {}).get("default_profile"),
        "default_index_repo": registry.get("index_substrate", {}).get("repo_name"),
        "owner_paths": owner_paths,
        "runtime_paths": runtime_paths,
        "public_contracts": public_contracts,
        "ui_surfaces": ui_surfaces,
        "api_surfaces": module.get("api_surfaces", []),
        "tests": tests,
        "upstream_modules": module.get("upstream_modules", []),
        "downstream_modules": module.get("downstream_modules", []),
        "known_gaps": module.get("known_gaps", []),
        "legacy_module_map_refs": module.get("legacy_module_map_refs", []),
        "docker_runtime_roots": module.get("docker_runtime_roots", []),
        "process_entrypoints": module.get("process_entrypoints", []),
        "resolved_prompt_assets": _resolve_prompt_assets(module, prompt_locator, repo_root),
        "path_lookup": path_lookup,
        "missing_paths": {
            "owner_paths": _missing_paths(owner_paths, repo_root),
            "runtime_paths": _missing_paths(runtime_paths, repo_root),
            "public_contracts": _missing_paths(public_contracts, repo_root),
            "ui_surfaces": _missing_paths(ui_surfaces, repo_root),
            "tests": _missing_paths(tests, repo_root),
        },
    }
    return payload


def _format_text(payload: dict[str, Any]) -> str:
    lines = [
        f"module_id: {payload['module_id']}",
        f"display_name: {payload.get('display_name')}",
        f"bounded_context: {payload.get('bounded_context')}",
        f"runtime_tier: {payload.get('runtime_tier')}",
        f"runtime_truth_status: {payload.get('runtime_truth_status')}",
        f"default_index: {payload.get('default_index_profile')} ({payload.get('default_index_repo')})",
        f"purpose: {payload.get('purpose')}",
    ]
    if payload.get("path_lookup"):
        path_lookup = payload["path_lookup"]
        lines.extend(
            [
                f"path_query: {path_lookup.get('query')}",
                f"path_match: {path_lookup.get('matched_field')} -> {path_lookup.get('matched_path')} "
                f"({path_lookup.get('match_kind')}, score={path_lookup.get('match_score')})",
            ]
        )
        if path_lookup.get("also_matched_modules"):
            lines.append("also_matched_modules:")
            for match in path_lookup["also_matched_modules"]:
                lines.append(
                    f"- {match['module_id']} via {match['matched_field']} -> {match['matched_path']} "
                    f"(score={match['match_score']})"
                )
    lines.append("")
    lines.append("owner_paths:")
    lines.extend(f"- {path}" for path in payload.get("owner_paths", []))
    lines.append("")
    lines.append("runtime_paths:")
    lines.extend(f"- {path}" for path in payload.get("runtime_paths", []))
    lines.append("")
    lines.append("resolved_prompt_assets:")
    for asset in payload.get("resolved_prompt_assets", []):
        resolved = asset.get("resolved_source_paths") or []
        if len(resolved) <= 1:
            lines.append(
                f"- {asset['asset_id']}: {asset.get('resolved_source_path') or '<unresolved>'} "
                f"(exists={asset.get('exists')})"
            )
        else:
            lines.append(f"- {asset['asset_id']} (exists={asset.get('exists')}):")
            lines.extend(f"  - {path}" for path in resolved)
    lines.append("")
    if payload.get("process_entrypoints"):
        lines.append("process_entrypoints:")
        for entry in payload["process_entrypoints"]:
            lines.append(f"- {entry.get('flow_id')}:")
            for key in ("frontend_entrypoints", "api_entrypoints", "service_entrypoints", "prompt_entrypoints"):
                values = entry.get(key) or []
                if values:
                    lines.append(f"  {key}:")
                    lines.extend(f"    - {value}" for value in values)
    lines.append("")
    lines.append("ui_surfaces:")
    lines.extend(f"- {path}" for path in payload.get("ui_surfaces", []))
    lines.append("")
    lines.append("api_surfaces:")
    lines.extend(f"- {path}" for path in payload.get("api_surfaces", []))
    lines.append("")
    lines.append("tests:")
    lines.extend(f"- {path}" for path in payload.get("tests", []))
    lines.append("")
    lines.append("docker_runtime_roots:")
    lines.extend(f"- {path}" for path in payload.get("docker_runtime_roots", []))
    lines.append("")
    lines.append("known_gaps:")
    lines.extend(f"- {gap}" for gap in payload.get("known_gaps", []))
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Locate Novel System module ownership, code paths, prompts, and tests.")
    parser.add_argument("--module", help="Module id, short name, or display name, e.g. ns.worldbook or worldbook")
    parser.add_argument("--path", help="Reverse lookup a file path or prompt path to its owning module")
    parser.add_argument("--list", action="store_true", help="List available module ids")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--prompt-locator", type=Path, default=DEFAULT_PROMPT_LOCATOR)
    args = parser.parse_args()

    registry = _load_json(args.registry)
    prompt_locator = _load_json(args.prompt_locator)

    if args.list:
        modules = [
            {"module_id": module["module_id"], "display_name": module.get("display_name") or module.get("module_name")}
            for module in registry.get("modules", [])
        ]
        print(
            json.dumps(modules, ensure_ascii=False, indent=2)
            if args.format == "json"
            else "\n".join(f"{module['module_id']}\t{module.get('display_name') or ''}" for module in modules)
        )
        return 0

    payload = build_module_payload(
        registry=registry,
        prompt_locator=prompt_locator,
        module_query=args.module,
        path_query=args.path,
        repo_root=REPO_ROOT,
    )
    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(_format_text(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
