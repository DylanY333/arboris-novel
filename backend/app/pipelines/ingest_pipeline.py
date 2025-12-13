from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Dict, List, Set, Optional

from ..services.rag_engine_service import RagEngineService

logger = logging.getLogger(__name__)


def _compute_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def run_ingest_for_project(
    project_id: str,
    base_dir: str = "knowledge/Inbox/ToProcess",
    rag_service: Optional[RagEngineService] = None,
) -> Dict[str, int]:
    """
    基礎安全版 ingest 流程：掃描 txt 檔並做 in-memory 去重。

    本函式為 Phase A 版本：
    - 僅使用 in-memory hash 去重，避免同一輪重複 chunk。
    - 尚未寫入向量庫，後續可接 RagEngineService.ingest_texts。
    """
    base_path = Path(base_dir)
    seen_hashes: Set[str] = set()

    total_files = 0
    ingested_files = 0
    skipped_files = 0
    total_chunks = 0

    if not base_path.exists():
        logger.warning("ingest base_dir not found: %s", base_path)
        return {
          "project_id": project_id,
          "total_files": 0,
          "ingested_files": 0,
          "skipped_files": 0,
          "total_chunks": 0,
        }

    for path in base_path.rglob("*.txt"):
        total_files += 1
        try:
            content = path.read_text(encoding="utf-8")
        except Exception:
            skipped_files += 1
            continue

        if not content.strip():
            skipped_files += 1
            continue

        chunks: List[str] = [c.strip() for c in content.split("\n\n") if c.strip()]
        local_new = 0
        for chunk in chunks:
            h = _compute_hash(chunk)
            if h in seen_hashes:
                continue
            seen_hashes.add(h)
            total_chunks += 1
            local_new += 1
            if rag_service and hasattr(rag_service, "ingest_texts"):
                try:
                    rag_service.ingest_texts(
                        project_id=project_id,
                        texts=[chunk],
                        category=None,
                        tags=[],
                        source_path=str(path),
                        metadata={"hash": h},
                    )
                except Exception:  # pragma: no cover - ingestion失敗不阻斷整體流程
                    logger.warning("Ingest chunk failed but continue: %s", path, exc_info=True)
            else:
                # TODO: 接入 RagEngineService.ingest_texts(project_id, [chunk], ...) when available
                pass
        if local_new > 0:
            ingested_files += 1
        else:
            skipped_files += 1

    logger.info(
        "Ingest summary | project_id=%s | files=%s | ingested=%s | skipped=%s | chunks=%s",
        project_id,
        total_files,
        ingested_files,
        skipped_files,
        total_chunks,
    )

    return {
        "project_id": project_id,
        "total_files": total_files,
        "ingested_files": ingested_files,
        "skipped_files": skipped_files,
        "total_chunks": total_chunks,
    }
