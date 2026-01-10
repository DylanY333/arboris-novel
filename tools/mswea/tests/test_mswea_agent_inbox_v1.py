import importlib.util
import json
import sys
from pathlib import Path


def _load_module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, Path(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_inbox_enqueue_and_list(tmp_path: Path, capsys) -> None:
    enqueue = _load_module("mswea_agent_inbox_enqueue_v1", "scripts/tools/mswea_agent_inbox_enqueue_v1.py")
    listing = _load_module("mswea_agent_inbox_list_v1", "scripts/tools/mswea_agent_inbox_list_v1.py")

    artifacts_root = tmp_path / "artifacts"
    rc = enqueue.main(
        [
            "--artifacts-root",
            str(artifacts_root),
            "--task-id",
            "FACTORY-021",
            "--source",
            "codex",
            "--payload-text",
            "descriptor payload",
        ]
    )
    assert rc == 0

    inbox_dir = artifacts_root / "agent_inbox_v1" / "entries"
    meta_files = list(inbox_dir.glob("*.json"))
    payload_files = list(inbox_dir.glob("*.payload"))
    assert len(meta_files) == 1
    assert len(payload_files) == 1

    meta = json.loads(meta_files[0].read_text(encoding="utf-8"))
    assert meta["task_id"] == "FACTORY-021"

    rc = listing.main(["--artifacts-root", str(artifacts_root)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "INBOX_JOBS_FOUND=1" in out
