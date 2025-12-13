"""占位：Inbox → rule-based 分類 → 產生 Knowledge_Index.json 的快速腳本。"""

from __future__ import annotations

import argparse
from pathlib import Path


def ingest_inbox(inbox_dir: Path, output: Path) -> dict:
    inbox_dir.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    # 佔位：實際會掃描 inbox、做關鍵字分類並輸出 JSON
    sample = {"items_scanned": 0, "output": str(output)}
    output.write_text("[]", encoding="utf-8")
    return sample


def main():
    parser = argparse.ArgumentParser(description="Process Inbox and emit Knowledge_Index.json (placeholder).")
    parser.add_argument("--inbox", type=Path, default=Path.cwd() / "knowledge" / "Inbox" / "ToProcess")
    parser.add_argument("--output", type=Path, default=Path.cwd() / "knowledge" / "Knowledge_Index" / "index.json")
    args = parser.parse_args()
    result = ingest_inbox(args.inbox, args.output)
    print(f"[ingest_inbox] done: {result}")


if __name__ == "__main__":
    main()
