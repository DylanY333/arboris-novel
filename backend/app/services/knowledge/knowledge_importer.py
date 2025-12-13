from __future__ import annotations

from pathlib import Path
from typing import List

from app.services.writing_knowledge.writing_knowledge_importer import KnowledgeEntry

ALLOWED_TYPES = ("knowhow", "outline", "revision", "scene", "technique")
ALLOWED_EXTENSIONS = {".md", ".txt"}


def parse_knowledge_folder(path: str | Path) -> List[KnowledgeEntry]:
    """Deterministically parse knowledge files under the given root."""
    root = Path(path)
    entries: List[KnowledgeEntry] = []

    if not root.exists() or not root.is_dir():
        return entries

    for folder in sorted(ALLOWED_TYPES):
        folder_path = root / folder
        if not folder_path.is_dir():
            continue

        for file_path in sorted(folder_path.iterdir(), key=lambda p: p.name):
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
                continue

            entries.append(_build_entry(file_path, folder, root))

    entries.sort(key=lambda entry: entry.id)
    return entries


def _build_entry(file_path: Path, folder: str, root: Path) -> KnowledgeEntry:
    relative_path = file_path.relative_to(root).as_posix()

    return KnowledgeEntry(
        id=file_path.stem.lower(),
        type=folder,
        usage_tags=[folder],
        pattern_features=[],
        writing_moves=[],
        guardrails=[],
        guardrails_refs=[],
        source_refs=[relative_path],
    )
