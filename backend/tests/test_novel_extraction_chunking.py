from __future__ import annotations

from app.services.novel_extraction_service import NovelExtractionService


def _build_service() -> NovelExtractionService:
    # Session 參數僅在實際執行時使用，測試僅需用到純文字切分邏輯
    return NovelExtractionService(session=None)  # type: ignore[arg-type]


def test_split_into_chunks_preserves_chapters():
    service = _build_service()
    text = (
        "書名：慶餘年\n作者：貓膩\n\n"
        "楔子 一塊黑布\n範慎很困難地撐著上眼皮，看著指頭算自己這輩子做過些什麼有意義的事情。\n\n"
        "第一章 故事會\n這一章講述了故事會的緣起與人物登場。\n\n"
        "章一　頭狼　上\n這一章描述了頭狼出場的情節，充滿張力。"
    )

    chunks = service._split_into_chunks(text, max_chars=8000)

    assert len(chunks) == 4
    assert chunks[0].startswith("前置內容")
    assert "楔子 一塊黑布" in chunks[1]
    assert "第一章 故事會" in chunks[2]
    assert "章一　頭狼　上" in chunks[3]


def test_chunk_respects_max_length_per_chapter():
    service = _build_service()
    chapter_title = "第一章 測試章節"
    long_paragraph = "這是一段很長的內容，用來測試切分是否會在超過限制時自動斷開。" * 200
    text = f"{chapter_title}\n{long_paragraph}"

    max_chars = 500
    chunks = service._split_into_chunks(text, max_chars=max_chars)

    assert len(chunks) > 1
    assert chapter_title in chunks[0]
    assert all(len(chunk) <= max_chars for chunk in chunks)
