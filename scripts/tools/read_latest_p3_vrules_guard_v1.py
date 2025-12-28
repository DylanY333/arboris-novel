from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

VRULES_PATH = Path("openspec/validators/read_latest_p3_vrules_v1.md")
SCAN_DIRS = [
    Path("frontend/components/writingdesk"),
    Path("frontend/services/writingdesk"),
]

RULE_RE = re.compile(r"^##\s+(V-\d+)")
TOKEN_RE = re.compile(r"^\s*-\s+(\S.+)")


class RuleParseError(RuntimeError):
    pass


def parse_vrules(path: Path) -> Dict[str, List[str]]:
    if not path.exists():
        raise RuleParseError(f"missing vrules file: {path}")

    rules: Dict[str, List[str]] = {}
    current_rule: str | None = None

    for line in path.read_text(encoding="utf-8").splitlines():
        rule_match = RULE_RE.match(line.strip())
        if rule_match:
            current_rule = rule_match.group(1)
            rules.setdefault(current_rule, [])
            continue

        token_match = TOKEN_RE.match(line)
        if token_match and current_rule:
            token = token_match.group(1).strip()
            if token:
                rules[current_rule].append(token)

    expected = [f"V-{i}" for i in range(1, 11)]
    missing = [rule for rule in expected if rule not in rules]
    if missing:
        raise RuleParseError(f"missing rules: {', '.join(missing)}")

    for rule_id in expected:
        tokens = rules.get(rule_id, [])
        if not tokens:
            raise RuleParseError(f"empty keyword list for {rule_id}")

    return rules


def scan_files(rules: Dict[str, List[str]]) -> Tuple[Dict[str, int], List[str]]:
    counts = {rule_id: 0 for rule_id in rules}
    hits: List[str] = []

    for scan_dir in SCAN_DIRS:
        if not scan_dir.exists():
            continue
        for path in scan_dir.rglob("*"):
            if not path.is_file():
                continue
            try:
                lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
            except OSError:
                continue
            for idx, line in enumerate(lines, start=1):
                for rule_id, tokens in rules.items():
                    for token in tokens:
                        if token in line:
                            counts[rule_id] += 1
                            hits.append(f"{path}:{idx}: {rule_id}: {token}")
    return counts, hits


def main() -> int:
    print(f"SSOT_VRULES={VRULES_PATH}")
    try:
        rules = parse_vrules(VRULES_PATH)
    except RuleParseError as exc:
        print(f"FAIL: {exc}")
        return 1

    counts, hits = scan_files(rules)
    for rule_id in sorted(counts.keys(), key=lambda r: int(r.split("-")[1])):
        print(f"{rule_id}_count={counts[rule_id]}")

    if hits:
        print("HITS:")
        for hit in hits:
            print(hit)
        print("FAIL")
        return 1

    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
