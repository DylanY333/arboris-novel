from app.services.rag.asr_validator_v1 import validate_asr


def test_valid_minimal_request():
    payload = {
        "novel_id": "novel-1",
        "chapter_id": "chapter-1",
        "scene_type": "intro",
        "intent": "establish tone",
    }
    report = validate_asr(payload)
    assert report["errors"] == []
    assert report["warnings"] == []


def test_missing_required_field():
    payload = {"project_id": "proj-2", "novel_id": "novel-2", "chapter_id": "chapter-2"}
    report = validate_asr(payload)
    assert report["errors"] == [
        {"code": "missing_required", "field": "intent", "message": "intent is required", "severity": "ERROR"},
        {"code": "missing_required", "field": "scene_type", "message": "scene_type is required", "severity": "ERROR"},
    ]
    assert report["warnings"] == []


def test_work_id_alias_warning_only():
    payload = {
        "project_id": "proj-3",
        "novel_id": "novel-3",
        "chapter_id": "chapter-3",
        "scene_type": "reveal",
        "intent": "reveal antagonist",
        "work_id": "legacy-3",
    }
    report = validate_asr(payload)
    assert report["errors"] == []
    assert report["warnings"] == [
        {
            "code": "deprecated_alias",
            "field": "work_id",
            "message": "work_id is a deprecated alias for novel_id",
            "severity": "WARN",
        }
    ]


def test_deterministic_reports():
    payload = {
        "project_id": "",
        "novel_id": "novel-4",
        "chapter_id": "",
        "scene_type": "intro",
        "intent": "",
        "work_id": "legacy-4",
    }
    first = validate_asr(payload)
    second = validate_asr(payload)
    assert first == second
