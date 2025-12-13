from __future__ import annotations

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

  logger.info("Running ingest...")
  res = ingest.ingest_document(sample_doc_id, sample_text, metadata={"source": "selftest"})
  logger.info("Ingest result: %s", res)

  logger.info("Building payload with rag snippets...")
  payload = story_rag.build_story_payload_with_rag(user_prompt="ancient temple battle", rag_top_k=3)
  logger.info("Payload rag_snippets count: %d", len(payload.get("rag_snippets", [])))

  logger.info("First snippet preview: %s",
              payload.get("rag_snippets", [{}])[0].get("text", "")[:80] if payload.get("rag_snippets") else "none")


if __name__ == "__main__":
  main()
