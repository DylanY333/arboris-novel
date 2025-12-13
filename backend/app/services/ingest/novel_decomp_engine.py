from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

# A text block with content and its start/end offsets within the source text.
Block = Tuple[str, int, int]


def _trim_span(text: str, start: int, end: int) -> Block:
    """Return trimmed block text with adjusted offsets."""
    span = text[start:end]
    leading = len(span) - len(span.lstrip("\n\r \t"))
    trailing = len(span) - len(span.rstrip("\n\r \t"))
    new_start = start + leading
    new_end = end - trailing
    return span.strip("\n\r \t"), new_start, new_end


def _split_blocks(text: str) -> List[Block]:
    """Split text by blank lines while preserving offsets."""
    if not text:
        return []
    blocks: List[Block] = []
    cursor = 0
    for match in re.finditer(r"\n\s*\n", text):
        start = cursor
        end = match.start()
        block = _trim_span(text, start, end)
        if block[0]:
            blocks.append(block)
        cursor = match.end()
    tail = _trim_span(text, cursor, len(text))
    if tail[0]:
        blocks.append(tail)
    return blocks


def _looks_like_heading(block: str) -> bool:
    """Heuristic: short, title-like lines act as chapter markers."""
    clean = block.strip()
    if _is_dialogue(clean):
        return False
    if len(clean.split()) <= 8 and 4 <= len(clean) <= 60:
        letters = sum(1 for ch in clean if ch.isalpha() or ch.isdigit())
        ratio = letters / max(len(clean), 1)
        return ratio >= 0.5
    if re.match(r"^[#*\d\s\-]+$", clean):
        return True
    return False


def _is_dialogue(block: str) -> bool:
    """Detect dialogue-style paragraphs to avoid splitting inside them."""
    stripped = block.lstrip()
    if not stripped:
        return False
    dialogue_prefixes = ("\"", "“", "”", "‘", "’", "「", "『", "—", "-", "…")
    if stripped.startswith(dialogue_prefixes):
        return True
    # Treat short alternating lines as dialogue clusters.
    return len(stripped) < 120 and stripped.count(":") >= 1


def _is_scene_break_marker(block: str) -> bool:
    clean = block.strip()
    if not clean:
        return False
    return any(token in clean for token in ("***", "---", "###", "***"))


def _join_blocks(blocks: List[Block], start_idx: int, end_idx: int, source_text: str) -> Block:
    start_offset = blocks[start_idx][1]
    end_offset = blocks[end_idx - 1][2]
    return _trim_span(source_text, start_offset, end_offset)


def _summarize(text: str, limit: int = 120) -> str:
    summary = text.strip().replace("\n", " ")
    return summary[:limit].strip()


def perform_chapter_split(raw_text: str) -> List[Dict[str, Any]]:
    """Split raw text into coarse chapters using headings or length fallbacks."""
    text = (raw_text or "").strip()
    if not text:
        return []

    blocks = _split_blocks(text)
    if not blocks:
        return []

    heading_indices = [idx for idx, blk in enumerate(blocks) if _looks_like_heading(blk[0])]
    chapters: List[Dict[str, Any]] = []

    if heading_indices:
        for cidx, start_idx in enumerate(heading_indices):
            end_idx = heading_indices[cidx + 1] if cidx + 1 < len(heading_indices) else len(blocks)
            content, start_off, end_off = _join_blocks(blocks, start_idx, end_idx, text)
            title = blocks[start_idx][0].strip() if blocks[start_idx][0] else None
            chapters.append(
                {
                    "id": f"ch-{cidx + 1}",
                    "index": cidx,
                    "title": title,
                    "text": content,
                    "normalized_text": content,
                    "start_offset": start_off,
                    "end_offset": end_off,
                    "ambiguous": False,
                    "summary": _summarize(content),
                }
            )
    else:
        target = max(3000, len(text) // 4 or 1)
        start_idx = 0
        current_len = 0
        chapter_idx = 0
        for idx, block in enumerate(blocks):
            current_len += len(block[0])
            if current_len >= target and idx + 1 < len(blocks):
                content, start_off, end_off = _join_blocks(blocks, start_idx, idx + 1, text)
                chapters.append(
                    {
                        "id": f"ch-{chapter_idx + 1}",
                        "index": chapter_idx,
                        "title": None,
                        "text": content,
                        "normalized_text": content,
                        "start_offset": start_off,
                        "end_offset": end_off,
                        "ambiguous": len(blocks) < 2,
                        "summary": _summarize(content),
                    }
                )
                chapter_idx += 1
                start_idx = idx + 1
                current_len = 0
        # Tail chapter
        if start_idx < len(blocks):
            content, start_off, end_off = _join_blocks(blocks, start_idx, len(blocks), text)
            chapters.append(
                {
                    "id": f"ch-{len(chapters) + 1}",
                    "index": len(chapters),
                    "title": None,
                    "text": content,
                    "normalized_text": content,
                    "start_offset": start_off,
                    "end_offset": end_off,
                    "ambiguous": len(blocks) < 2,
                    "summary": _summarize(content),
                }
            )

    return chapters


def perform_scene_split(chapter_text: str) -> List[Dict[str, Any]]:
    """Split a chapter into scenes using paragraph density and break markers."""
    text = (chapter_text or "").strip()
    if not text:
        return []

    blocks = _split_blocks(text)
    if not blocks:
        return []

    target = max(800, len(text) // 6 or 1)
    scenes: List[Dict[str, Any]] = []
    start_idx = 0
    current_len = 0
    dialogue_run = 0

    for idx, block in enumerate(blocks):
        is_dialogue = _is_dialogue(block[0])
        dialogue_run = dialogue_run + 1 if is_dialogue else 0
        current_len += len(block[0])
        end_of_blocks = idx + 1 == len(blocks)
        hard_break = _is_scene_break_marker(block[0])
        long_enough = current_len >= target and dialogue_run == 0
        should_split = (hard_break or long_enough) and not end_of_blocks

        if should_split:
            content, start_off, end_off = _join_blocks(blocks, start_idx, idx + 1, text)
            scenes.append(
                {
                    "id": f"sc-{len(scenes) + 1}",
                    "index": len(scenes),
                    "text": content,
                    "normalized_text": content,
                    "start_offset": start_off,
                    "end_offset": end_off,
                    "ambiguous": hard_break and dialogue_run > 0,
                }
            )
            start_idx = idx + 1
            current_len = 0
            dialogue_run = 0

    if start_idx < len(blocks):
        content, start_off, end_off = _join_blocks(blocks, start_idx, len(blocks), text)
        scenes.append(
            {
                "id": f"sc-{len(scenes) + 1}",
                "index": len(scenes),
                "text": content,
                "normalized_text": content,
                "start_offset": start_off,
                "end_offset": end_off,
                "ambiguous": False,
            }
        )

    return scenes


def perform_segment_split(scene_text: str) -> List[Dict[str, Any]]:
    """Split a scene into fine-grained segments without breaking dialogue clusters."""
    text = (scene_text or "").strip()
    if not text:
        return []

    blocks = _split_blocks(text)
    if not blocks:
        return []

    segments: List[Dict[str, Any]] = []
    cursor = 0
    target = max(400, len(text) // 8 or 1)

    while cursor < len(blocks):
        block = blocks[cursor]
        is_dialogue = _is_dialogue(block[0])
        end_cursor = cursor + 1

        if is_dialogue:
            while end_cursor < len(blocks) and _is_dialogue(blocks[end_cursor][0]):
                end_cursor += 1
        else:
            # Grow until target reached or next block is a dialogue (avoid cutting dialogues).
            while (
                end_cursor < len(blocks)
                and not _is_dialogue(blocks[end_cursor][0])
                and len(_join_blocks(blocks, cursor, end_cursor + 1, text)[0]) < target
            ):
                end_cursor += 1

        content, start_off, end_off = _join_blocks(blocks, cursor, end_cursor, text)
        segments.append(
            {
                "id": f"seg-{len(segments) + 1}",
                "index": len(segments),
                "text": content,
                "normalized_text": content,
                "start_offset": start_off,
                "end_offset": end_off,
                "is_dialogue_cluster": is_dialogue,
            }
        )
        cursor = end_cursor

    return segments


def decompose_novel(
    raw_text: str,
    *,
    novel_id: Optional[str] = None,
    source_uri: Optional[str] = None,
    language: Optional[str] = None,
    batch_id: Optional[str] = None,
    right_status: Optional[str] = None,
) -> Dict[str, Any]:
    """Main entry: chapter → scene → segment assembly."""
    chapters = perform_chapter_split(raw_text)
    scenes: List[Dict[str, Any]] = []
    segments: List[Dict[str, Any]] = []

    for chapter in chapters:
        chapter_base = chapter.get("start_offset", 0)
        chapter_scenes = perform_scene_split(chapter["text"])
        for sidx, scene in enumerate(chapter_scenes):
            scene_id = f"{chapter['id']}-sc{sidx + 1}"
            scene_start = chapter_base + scene["start_offset"]
            scene_end = chapter_base + scene["end_offset"]
            scene_entry = dict(scene)
            scene_entry.update(
                {
                    "id": scene_id,
                    "chapter_id": chapter["id"],
                    "start_offset": scene_start,
                    "end_offset": scene_end,
                }
            )
            scenes.append(scene_entry)

            scene_segments = perform_segment_split(scene["text"])
            for seg_idx, segment in enumerate(scene_segments):
                seg_id = f"{scene_id}-seg{seg_idx + 1}"
                seg_start = scene_start + segment["start_offset"]
                seg_end = scene_start + segment["end_offset"]
                seg_entry = dict(segment)
                seg_entry.update(
                    {
                        "id": seg_id,
                        "scene_id": scene_id,
                        "chapter_id": chapter["id"],
                        "start_offset": seg_start,
                        "end_offset": seg_end,
                    }
                )
                segments.append(seg_entry)

    coverage = sum(len(seg["text"]) for seg in segments)
    raw_len = len(raw_text or "")
    segmentation_ok = bool(chapters and scenes and segments and raw_len > 0 and coverage / max(raw_len, 1) > 0.8)

    metadata = {
        "novel_id": novel_id,
        "source_uri": source_uri,
        "language": language,
        "right_status": right_status,
        "batch_id": batch_id,
        "version": "v1",
        "chapter_count": len(chapters),
        "scene_count": len(scenes),
        "segment_count": len(segments),
        "word_count": len((raw_text or "").split()),
        "segmentation_ok": segmentation_ok,
        "coverage_ratio": coverage / max(raw_len, 1) if raw_len else 0.0,
    }

    return {
        "chapters": chapters,
        "scenes": scenes,
        "segments": segments,
        "metadata": metadata,
    }
