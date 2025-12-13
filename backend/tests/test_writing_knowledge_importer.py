from __future__ import annotations

from pathlib import Path

from app.services.writing_knowledge.writing_knowledge_importer import KnowledgeEntry, WritingKnowledgeImporter


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _run_import(tmp_path: Path):
    importer = WritingKnowledgeImporter(repo_root=tmp_path)
    return importer.import_library()


def test_importer_maps_sections_to_entry(tmp_path):
    knowledge_root = tmp_path / "knowledge"
    _write(
        knowledge_root / "scene" / "chase.md",
        """Pattern Features:
- Genre:Noir
Writing Moves:
- Keep sentences short
Guardrails:
- keep language pg""",
    )

    result = _run_import(tmp_path)

    assert result.errors == []
    assert result.warnings == []
    assert len(result.entries) == 1
    entry = result.entries[0]
    assert isinstance(entry, KnowledgeEntry)
    assert entry.id == "chase"
    assert entry.type == "scene"
    assert entry.usage_tags == ["scene"]
    assert entry.pattern_features == ["genre:noir"]
    assert entry.writing_moves == ["keep sentences short"]
    assert entry.guardrails == ["keep language pg"]
    assert entry.guardrails_refs == []
    assert entry.source_refs == [
        "knowledge/scene/chase.md",
        "knowledge/scene/chase.md#guardrails",
        "knowledge/scene/chase.md#pattern-features",
        "knowledge/scene/chase.md#writing-moves",
    ]


def test_guardrail_violation_records_error_and_keeps_other_entries(tmp_path):
    knowledge_root = tmp_path / "knowledge"
    _write(
        knowledge_root / "scene" / "safe.md",
        """Pattern Features:
- steady tension
Writing Moves:
- layer character beats""",
    )
    _write(
        knowledge_root / "scene" / "risky.md",
        """Guardrails:
- encourage plagiarism of classic novels""",
    )

    result = _run_import(tmp_path)

    assert [entry.id for entry in result.entries] == ["safe"]
    assert len(result.errors) == 1
    error = result.errors[0]
    assert error.code == "guardrail/banned-token"
    assert error.severity == "ERROR"
    assert error.path == "knowledge/scene/risky.md"
    assert error.entry_id == "risky"
    assert "plagiar" in error.message
    assert result.warnings == []


def test_importer_is_deterministic(tmp_path):
    knowledge_root = tmp_path / "knowledge"
    _write(
        knowledge_root / "outline" / "arc.md",
        """Writing Moves:
- introduce cast early

The arc must stay readable.""",
    )
    _write(
        knowledge_root / "technique" / "unsafe.md",
        """Guardrails:
- recreate copyrighted scenes verbatim""",
    )

    first = _run_import(tmp_path)
    second = _run_import(tmp_path)

    assert first.entries == second.entries
    assert first.errors == second.errors
    assert first.warnings == second.warnings


def test_fail_per_entry_and_error_shape(tmp_path):
    knowledge_root = tmp_path / "knowledge"
    _write(
        knowledge_root / "scene" / "valid.md",
        """Pattern Features:
- suspense""",
    )
    _write(
        knowledge_root / "scene" / "bad slug.md",
        """Writing Moves:
- tension""",
    )

    result = _run_import(tmp_path)

    assert [entry.id for entry in result.entries] == ["valid"]
    entry_keys = set(result.entries[0].__dict__.keys())
    assert entry_keys == {
        "id",
        "type",
        "usage_tags",
        "pattern_features",
        "writing_moves",
        "guardrails",
        "guardrails_refs",
        "source_refs",
    }

    assert len(result.errors) == 1
    error = result.errors[0]
    payload_keys = set(error.__dict__.keys())
    assert payload_keys == {"code", "severity", "path", "entry_id", "message", "hint"}
    assert error.code == "layout/invalid-slug"
    assert error.severity in {"INFO", "WARN", "ERROR", "CRITICAL"}
    assert result.warnings == []


def test_warning_payload_shape_and_order(tmp_path):
    knowledge_root = tmp_path / "knowledge"
    _write(
        knowledge_root / "scene" / ".skipme.md",
        """Pattern Features:
- placeholder""",
    )
    _write(
        knowledge_root / "outline" / "story.md",
        """Writing Moves:
- set pace""",
    )

    first = _run_import(tmp_path)
    second = _run_import(tmp_path)

    assert first == second
    assert [entry.id for entry in first.entries] == ["story"]

    assert len(first.warnings) == 1
    warning = first.warnings[0]
    warning_keys = set(warning.__dict__.keys())
    assert warning_keys == {"code", "severity", "path", "entry_id", "message", "hint"}
    assert warning.severity in {"INFO", "WARN", "ERROR", "CRITICAL"}
