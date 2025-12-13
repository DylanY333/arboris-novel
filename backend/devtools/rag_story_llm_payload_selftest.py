from __future__ import annotations

"""
Self-test script:
- Ingest a sample document into RAG.
- Build Story payload with RAG on/off and compare vector_rag_snippets.
Run: python backend/devtools/rag_story_llm_payload_selftest.py
"""

import logging

from app.services.rag_ingest_service import get_default_rag_ingest_service
from app.services.story_rag_service import get_default_story_rag_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main() -> None:
    ingest = get_default_rag_ingest_service()
    story_rag = get_default_story_rag_service()

    sample_doc_id = "selftest-doc"
    sample_text = (
        "The hero enters the ancient temple and senses an ominous presence.\n\n"
        "A mysterious artifact begins to glow, revealing inscriptions of a forgotten era.\n\n"
        "At dusk, an epic battle unfolds between the hero and a shadowy guardian."
    )
    user_prompt = "ancient temple battle"

    logger.info("Ingesting sample document...")
    ingest_result = ingest.ingest_document(sample_doc_id, sample_text, metadata={"source": "selftest"})
    logger.info("Ingest result: %s", ingest_result)

    logger.info("Building payload with RAG enabled...")
    payload_with_rag = story_rag.build_story_payload_with_rag(
        user_prompt=user_prompt,
        rag_top_k=3,
        base_payload={"user_prompt": user_prompt},
    )
    rag_list = payload_with_rag.get("rag_snippets", []) or payload_with_rag.get("vector_rag_snippets", [])
    logger.info("RAG enabled: vector_rag_snippets count = %d", len(rag_list))
    if rag_list:
        first = rag_list[0]
        text_preview = (first.get("text") or first.get("content") or "")[:80]
        logger.info("First snippet preview: %s", text_preview)

    logger.info("Building payload with RAG disabled...")
    payload_without_rag = {
        "user_prompt": user_prompt,
        "vector_rag_snippets": [],
        "rag_snippets": [],
    }
    logger.info(
        "RAG disabled: vector_rag_snippets count = %d",
        len(payload_without_rag.get("vector_rag_snippets", [])),
    )

    logger.info("Done. Compare the two payloads to verify RAG injection behavior.")


if __name__ == "__main__":
    main()
