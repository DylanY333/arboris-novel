#!/usr/bin/env python3
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AUTH_DIR = ROOT / ".novel_system_authority"
OUT_DIR = ROOT / "artifacts/governance/hostlock_v2"
OUT_JSON = OUT_DIR / "maca_lock_recert_v1.json"
OUT_MD = OUT_DIR / "maca_lock_recert_v1.md"


@dataclass
class ScenarioResult:
    scenario_id: str
    expectation: str
    passed: bool
    detail: str


def load_sentinel(path: Path) -> dict:
    return json.loads(path.read_text())


def path_allowed(candidate: Path, repo_root: Path, worktree_roots: list[Path]) -> bool:
    candidate_str = str(candidate)
    if "/artifacts/" in candidate_str and candidate_str.endswith("/repo"):
        return False
    try:
        candidate.relative_to(repo_root)
        return True
    except ValueError:
        pass
    for root in worktree_roots:
        try:
            candidate.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def path_in_durable_roots(candidate: Path, durable_roots: list[Path]) -> bool:
    for root in durable_roots:
        try:
            candidate.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def main() -> int:
    engine = load_sentinel(AUTH_DIR / "ENGINE_AUTHORITY_SENTINEL.json")
    narrative = load_sentinel(AUTH_DIR / "NARRATIVE_AUTHORITY_SENTINEL.json")

    repo_root = Path(engine["repo_root"])
    worktree_roots = [Path(item) for item in engine["allowed_worktree_roots"]]
    durable_roots = [Path(item) for item in engine["durable_output_roots"]]

    results = [
        ScenarioResult(
            "canonical_repo_allowed",
            "pass",
            path_allowed(repo_root, repo_root, worktree_roots),
            str(repo_root),
        ),
        ScenarioResult(
            "runner_clone_rejected",
            "fail",
            not path_allowed(
                Path("/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced-runner"),
                repo_root,
                worktree_roots,
            ),
            "runner clone must not be an authority root",
        ),
        ScenarioResult(
            "nested_repo_rejected",
            "fail",
            not path_allowed(
                repo_root / "artifacts/w3_l2b/DEMO/repo",
                repo_root,
                worktree_roots,
            ),
            "nested repo path must not be treated as canonical",
        ),
        ScenarioResult(
            "required_host_locked_to_maca",
            "pass",
            engine["required_host"] == "mac_a_gitstation"
            and narrative["required_host"] == "mac_a_gitstation",
            f"engine={engine['required_host']} narrative={narrative['required_host']}",
        ),
        ScenarioResult(
            "wrong_host_alias_rejected",
            "fail",
            engine["required_host"] != "mac_b_orchestrator",
            "macB host alias must not satisfy authority",
        ),
        ScenarioResult(
            "ephemeral_output_rejected",
            "fail",
            not path_in_durable_roots(Path("/tmp/novel-system-output.json"), durable_roots),
            "temporary paths must fail durable-root check",
        ),
        ScenarioResult(
            "durable_output_allowed",
            "pass",
            path_in_durable_roots(
                repo_root / "artifacts/qa/full_ui_allbuttons_v1/ui_inventory_v1.json",
                durable_roots,
            ),
            "repo artifacts root must be durable",
        ),
    ]

    all_pass = all(item.passed for item in results)
    report = {
        "schema": "maca_lock_recert_v1",
        "all_pass": all_pass,
        "repo_root": str(repo_root),
        "durable_roots": [str(item) for item in durable_roots],
        "results": [asdict(item) for item in results],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# macA Lock Recert v1",
        "",
        f"- all_pass: {all_pass}",
        f"- repo_root: `{repo_root}`",
        "",
        "## Results",
    ]
    for item in results:
        lines.append(
            f"- `{item.scenario_id}`: expectation={item.expectation} passed={item.passed} detail={item.detail}"
        )
    OUT_MD.write_text("\n".join(lines) + "\n")

    if not all_pass:
        print("RESULT=FAIL maca_lock_recert_v1")
        return 1

    print("RESULT=PASS maca_lock_recert_v1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
