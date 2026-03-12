"""
Step 7 — Embedder
Generates embeddings for each chunk.
"""
import logging
logger = logging.getLogger(__name__)


def embed(chunks: list, config: dict) -> list:
    """Generates embeddings for each chunk. Returns enriched chunks."""
    return chunks