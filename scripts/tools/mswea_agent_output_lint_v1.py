#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Iterable, List, Optional, Sequence


RULES = {
    "git_ops": r"\bgit\s+(merge|checkout|push|reset|rebase|commit)\b",
    "fs_ops": r"\b(rm|mv|chmod|chown)\b",
    "sudo": r"\bsudo\b",
    "pipes": r"\|",
    "redirect": r"\>\>?|\<",
    "subshell": r"\$\([^\n]+\)|`[^\n]+`",
}

ALLOWED_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".patch", ".diff", ".log"}


def _compile_rules() -> List[tuple[str, re.Pattern[str]]]:
    return [(name, re.compile(pattern, re.IGNORECASE)) for name, pattern in RULES.items()]


def _iter_files(paths: Sequence[Path]) -> Iterable[Path]:
    for path in paths:
        if path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file() and child.suffix in ALLOWED_SUFFIXES:
                    yield child
        elif path.is_file():
            yield path


def _scan_text(text: str, label: str, rules: Sequence[tuple[str, re.Pattern[str]]]) -> List[dict]:
    matches: List[dict] = []
    for idx, line in enumerate(text.splitlines(), start=1):
        for name, pattern in rules:
            if pattern.search(line):
                matches.append({"label": label, "line": idx, "rule": name, "content": line.strip()})
    return matches


def _scan_paths(paths: Sequence[Path], rules: Sequence[tuple[str, re.Pattern[str]]]) -> List[dict]:
    matches: List[dict] = []
    for path in _iter_files(paths):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        matches.extend(_scan_text(text, str(path), rules))
    return matches


def _write_reports(out_dir: Optional[Path], matches: List[dict]) -> None:
    if not out_dir:
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "agent_output_lint_v1.json"
    md_path = out_dir / "agent_output_lint_v1.md"

    payload = {"schema_version": "agent_output_lint_v1", "matches": matches}
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# Agent Output Lint v1",
        "",
        f"LINT_VERSION=v1",
        f"LINT_RESULT={'FAIL' if matches else 'PASS'}",
        f"MATCHED_RULES={len(matches)}",
    ]
    for match in matches:
        lines.append(f"- {match['label']}:{match['line']} rule={match['rule']}")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA agent output lint v1")
    parser.add_argument("--path", action="append", default=[])
    parser.add_argument("--text")
    parser.add_argument("--out-dir")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    rules = _compile_rules()
    matches: List[dict] = []
    if args.text:
        matches.extend(_scan_text(args.text, "<text>", rules))
    if args.path:
        paths = [Path(value).expanduser() for value in args.path]
        matches.extend(_scan_paths(paths, rules))

    _write_reports(Path(args.out_dir).expanduser() if args.out_dir else None, matches)

    print("LINT_VERSION=v1")
    print(f"LINT_RESULT={'FAIL' if matches else 'PASS'}")
    print(f"MATCHED_RULES={len(matches)}")
    return 1 if matches else 0


if __name__ == "__main__":
    raise SystemExit(main())
