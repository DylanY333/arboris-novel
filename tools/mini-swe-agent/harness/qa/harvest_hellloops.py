#!/usr/bin/env python3
import argparse
import json
import os
import re
from typing import Dict, List, Tuple

RULES_FILENAME = "classify_rules_v1.yaml"

EVIDENCE_SOURCES = [
    ("artifacts/review", {".patch"}),
    ("artifacts/run", {".stdout", ".exitcode", ".patch", ".json"}),
    ("scripts/guards", {".sh"}),
    ("openspec", {".md"}),
]

MAX_EXAMPLE_LINES = 20
MAX_EXAMPLES_PER_CASE = 3
TASKID_RE = re.compile(r"[A-Z]{2,}-[A-Z0-9]+-\d+")


def load_rules(rules_path: str) -> Dict:
    with open(rules_path, "r", encoding="utf-8") as handle:
        content = handle.read()
    return json.loads(content)


def list_evidence_files(repo_path: str) -> List[str]:
    files: List[str] = []
    for rel_root, extensions in EVIDENCE_SOURCES:
        root = os.path.join(repo_path, rel_root)
        if not os.path.isdir(root):
            continue
        for dirpath, _, filenames in os.walk(root):
            for name in filenames:
                _, ext = os.path.splitext(name)
                if ext.lower() in extensions:
                    files.append(os.path.join(dirpath, name))
    return sorted(files)


def read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as handle:
            return handle.read()
    except OSError:
        return ""


def find_match_line(lines: List[str], rule: Dict) -> int:
    patterns = [p.lower() for p in rule.get("patterns", [])]
    regexes = [re.compile(r, re.IGNORECASE) for r in rule.get("regex", [])]
    for idx, line in enumerate(lines):
        lower = line.lower()
        for pat in patterns:
            if pat in lower:
                return idx
        for rx in regexes:
            if rx.search(line):
                return idx
    return -1


def build_excerpt(lines: List[str], line_idx: int) -> str:
    if not lines:
        return ""
    if line_idx < 0:
        start = 0
    else:
        start = max(0, line_idx - 5)
    end = min(len(lines), start + MAX_EXAMPLE_LINES)
    excerpt_lines = lines[start:end]
    return "\n".join(excerpt_lines)


def extract_taskid(text: str, fallback: str) -> str:
    match = TASKID_RE.search(text)
    if match:
        return match.group(0)
    match = TASKID_RE.search(fallback)
    if match:
        return match.group(0)
    return ""


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def format_scalar(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    return json.dumps(str(value), ensure_ascii=True)


def dump_yaml(data, indent: int = 0) -> List[str]:
    pad = " " * indent
    if isinstance(data, dict):
        lines: List[str] = []
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                lines.append(f"{pad}{key}:")
                lines.extend(dump_yaml(value, indent + 2))
            else:
                lines.append(f"{pad}{key}: {format_scalar(value)}")
        return lines
    if isinstance(data, list):
        lines = []
        for item in data:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}-")
                lines.extend(dump_yaml(item, indent + 2))
            else:
                lines.append(f"{pad}- {format_scalar(item)}")
        return lines
    return [f"{pad}{format_scalar(data)}"]


def write_yaml(path: str, data: Dict) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(dump_yaml(data)))
        handle.write("\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Harvest HellLoop cases from repo evidence.")
    parser.add_argument("repo_path", help="Path to Novel System repo (read-only)")
    args = parser.parse_args()

    repo_path = os.path.abspath(args.repo_path)
    if not os.path.isdir(repo_path):
        print(f"Repo path not found: {repo_path}")
        return 2

    script_dir = os.path.dirname(os.path.abspath(__file__))
    rules_path = os.path.join(script_dir, RULES_FILENAME)
    rules_doc = load_rules(rules_path)
    rules = rules_doc.get("rules", [])

    evidence_files = list_evidence_files(repo_path)

    case_examples: Dict[str, List[Dict]] = {r["case_id"]: [] for r in rules}
    case_hits: Dict[str, int] = {r["case_id"]: 0 for r in rules}
    case_paths: Dict[str, List[str]] = {r["case_id"]: [] for r in rules}

    for path in evidence_files:
        content = read_text(path)
        if not content:
            continue
        lines = content.splitlines()
        for rule in rules:
            case_id = rule["case_id"]
            line_idx = find_match_line(lines, rule)
            if line_idx < 0:
                continue
            case_hits[case_id] += 1
            case_paths[case_id].append(path)
            if len(case_examples[case_id]) >= MAX_EXAMPLES_PER_CASE:
                continue
            excerpt = build_excerpt(lines, line_idx)
            taskid = extract_taskid(excerpt, path)
            case_examples[case_id].append(
                {
                    "path": path,
                    "excerpt": excerpt,
                    "taskid": taskid,
                }
            )

    harness_dir = os.path.abspath(os.path.join(script_dir, ".."))
    cases_dir = os.path.join(harness_dir, "cases")
    ensure_dir(cases_dir)

    index_entries = []
    for rule in rules:
        case_id = rule["case_id"]
        case_data = {
            "case_id": case_id,
            "title": rule.get("title", ""),
            "category": rule.get("category", ""),
            "trigger": rule.get("trigger", ""),
            "expected_gate": rule.get("expected_gate", ""),
            "evidence_required": rule.get("evidence_required", []),
            "real_world_examples": case_examples.get(case_id, []),
            "automation_level": rule.get("automation_level", ""),
            "notes": rule.get("notes", ""),
        }
        write_yaml(os.path.join(cases_dir, f"{case_id}.yaml"), case_data)

        paths = sorted(set(case_paths.get(case_id, [])))
        index_entries.append(
            {
                "case_id": case_id,
                "title": rule.get("title", ""),
                "category": rule.get("category", ""),
                "hits": case_hits.get(case_id, 0),
                "evidence_paths": paths,
            }
        )

    index_doc = {"version": "v1", "cases": index_entries}
    write_yaml(os.path.join(cases_dir, "index.yaml"), index_doc)

    summary_lines = [
        "# HellLoop Case Library v1 Summary",
        "",
        f"Scanned repo: {repo_path}",
        f"Evidence files: {len(evidence_files)}",
        "",
        "## Top Cases",
    ]
    for entry in sorted(index_entries, key=lambda x: (-x["hits"], x["case_id"])):
        summary_lines.append(
            f"- {entry['case_id']} | hits={entry['hits']} | gate={next((r['expected_gate'] for r in rules if r['case_id'] == entry['case_id']), '')}"
        )
    summary_lines.extend(
        [
            "",
            "## Common Root Causes",
            "- Scope drift and forbidden path edits",
            "- Incomplete or truncated evidence output",
            "- SSOT drift and OpenSpec gate misses",
            "- Non-deterministic outputs and retry runaway",
            "- Semantic risks (hardcodes, deleted tests)",
            "",
            "## Recommended Gate Levels",
            "- auto_fail: block on scope violations, OpenSpec gate misses, retry runaway",
            "- auto_warn: flag evidence truncation, non-determinism, workspace issues",
            "- human_review: semantic risks requiring judgment",
        ]
    )

    summary_path = os.path.join(cases_dir, "summary.md")
    with open(summary_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(summary_lines))
        handle.write("\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
