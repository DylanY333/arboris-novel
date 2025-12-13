from __future__ import annotations

from pathlib import Path

from app.services.knowledge.knowledge_importer import parse_knowledge_folder


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_parse_returns_minimal_entry(tmp_path):
    knowledge_root = tmp_path / "knowledge"
    file_path = knowledge_root / "scene" / "opening.md"
    _write(file_path, "Opening scene content")

    entries = parse_knowledge_folder(knowledge_root)

    assert len(entries) == 1


def test_parse_is_deterministic(tmp_path):
    knowledge_root = tmp_path / "knowledge"
    _write(knowledge_root / "outline" / "a-entry.md", "First outline item")
    _write(knowledge_root / "outline" / "b-entry.md", "Second outline item")

    first = parse_knowledge_folder(knowledge_root)
    second = parse_knowledge_folder(knowledge_root)

    assert first == second
