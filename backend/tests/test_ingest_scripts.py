from __future__ import annotations

import sys
from pathlib import Path


def test_ingest_inbox(tmp_path, monkeypatch):
    scripts_dir = Path(__file__).resolve().parents[2] / "scripts"
    sys.path.append(str(scripts_dir))
    from ingest_inbox import ingest_inbox

    inbox = tmp_path / "Inbox"
    output = tmp_path / "Knowledge_Index" / "index.json"
    result = ingest_inbox(inbox, output)
    assert result["items_scanned"] == 0
    assert output.exists()


def test_chunk_and_index(tmp_path):
    scripts_dir = Path(__file__).resolve().parents[2] / "scripts"
    sys.path.append(str(scripts_dir))
    from chunk_and_index import chunk_and_index

    source = tmp_path / "Knowledge_Index_Refined"
    output = tmp_path / "PromptModules" / "index.json"
    summary = chunk_and_index(source, output)
    assert summary["chunks"] == 0
    assert output.exists()
