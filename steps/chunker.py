"""
Step 5 — Chunker
Structure-aware chunking based on extracted features.
Produces chunks from facts, conditions, ruling_summary, and key_principle.
Each chunk inherits ruling metadata and carries chunk_type + chunk_index.
"""

import os
import json
import logging

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def _chunk_list(items: list, chunk_size: int, overlap: int) -> list[list]:
    """
    Splits a list into overlapping chunks of chunk_size.
    Last chunk may be smaller — that's fine.
    """
    if not items:
        return []

    chunks = []
    step   = max(1, chunk_size - overlap)
    start  = 0

    while start < len(items):
        chunk = items[start: start + chunk_size]
        chunks.append(chunk)
        start += step

    return chunks


def _base_metadata(metadata: dict) -> dict:
    """Returns the metadata fields to carry on every chunk."""
    return {
        "ruling_id":   metadata.get("ruling_id"),
        "ruling_date": metadata.get("ruling_date"),
        "issued_by":   metadata.get("issued_by"),
        "subject":     metadata.get("subject"),
    }


def _fact_to_text(fact: dict | str) -> str:
    """Converts a fact entry to a plain string."""
    if isinstance(fact, str):
        return fact.strip()
    if isinstance(fact, dict):
        return fact.get("description") or " ".join(str(v) for v in fact.values() if v)
    return str(fact)


def _condition_to_text(condition: dict | str) -> str:
    """Converts a condition entry to a plain string."""
    if isinstance(condition, str):
        return condition.strip()
    if isinstance(condition, dict):
        return condition.get("description") or " ".join(str(v) for v in condition.values() if v)
    return str(condition)


# ─────────────────────────────────────────────
# CHUNKERS PER TYPE
# ─────────────────────────────────────────────

def _chunk_facts(features: dict, metadata: dict, config: dict) -> list[dict]:
    """Chunks facts list into overlapping chunks."""
    facts = features.get("facts")
    if not facts:
        logger.debug("No facts found — skipping facts chunking")
        return []

    chunk_size = config["chunking"].get("facts_per_chunk", 5)
    overlap    = config["chunking"].get("facts_overlap", 2)
    base       = _base_metadata(metadata)
    chunks     = []

    for idx, fact_group in enumerate(_chunk_list(facts, chunk_size, overlap)):
        text = "\n".join(_fact_to_text(f) for f in fact_group)
        chunks.append({
            **base,
            "chunk_type":  "facts",
            "chunk_index": idx,
            "text":        text,
        })

    logger.debug(f"Facts chunks: {len(chunks)}")
    return chunks


def _chunk_conditions(features: dict, metadata: dict, config: dict) -> list[dict]:
    """Chunks conditions list into overlapping chunks."""
    conditions = features.get("conditions")
    if not conditions:
        logger.debug("No conditions found — skipping conditions chunking")
        return []

    chunk_size = config["chunking"].get("conditions_per_chunk", 3)
    overlap    = config["chunking"].get("conditions_overlap", 1)
    base       = _base_metadata(metadata)
    chunks     = []

    for idx, condition_group in enumerate(_chunk_list(conditions, chunk_size, overlap)):
        text = "\n".join(_condition_to_text(c) for c in condition_group)
        chunks.append({
            **base,
            "chunk_type":  "conditions",
            "chunk_index": idx,
            "text":        text,
        })

    logger.debug(f"Conditions chunks: {len(chunks)}")
    return chunks


def _chunk_summary(features: dict, metadata: dict) -> list[dict]:
    """Wraps ruling_summary as a single chunk."""
    summary = features.get("ruling_summary")
    if not summary or not str(summary).strip():
        logger.debug("No ruling_summary found — skipping")
        return []

    return [{
        **_base_metadata(metadata),
        "chunk_type":  "ruling_summary",
        "chunk_index": 0,
        "text":        str(summary).strip(),
    }]


def _chunk_key_principle(features: dict, metadata: dict) -> list[dict]:
    """Wraps key_principle as a single chunk."""
    principle = features.get("key_principle")
    if not principle or not str(principle).strip():
        logger.debug("No key_principle found — skipping")
        return []

    return [{
        **_base_metadata(metadata),
        "chunk_type":  "key_principle",
        "chunk_index": 0,
        "text":        str(principle).strip(),
    }]


# ─────────────────────────────────────────────
# SAVE CHUNKS
# ─────────────────────────────────────────────

def _save_chunks(chunks: list, filename: str, config: dict) -> None:
    """Saves chunks as a JSON file if configured."""
    if not config["paths"].get("save_chunks", False):
        return
    chunks_folder = config["paths"]["chunks_folder"]
    os.makedirs(chunks_folder, exist_ok=True)
    base       = os.path.splitext(filename)[0]
    json_path  = os.path.join(chunks_folder, f"{base}_chunks.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    logger.debug(f"Chunks saved: {json_path}")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def chunk(metadata: dict, features: dict, config: dict, filename: str = "unknown.pdf") -> list[dict]:
    """
    Splits extracted features into chunks.
    Each chunk carries ruling metadata + chunk_type + chunk_index + text.
    Returns list of chunk dicts.
    """
    chunks = []

    chunks += _chunk_facts(features, metadata, config)
    chunks += _chunk_conditions(features, metadata, config)
    chunks += _chunk_summary(features, metadata)
    chunks += _chunk_key_principle(features, metadata)

    logger.info(f"Chunking OK — {len(chunks)} chunks total "
                f"(facts: {sum(1 for c in chunks if c['chunk_type'] == 'facts')}, "
                f"conditions: {sum(1 for c in chunks if c['chunk_type'] == 'conditions')}, "
                f"summary: {sum(1 for c in chunks if c['chunk_type'] == 'ruling_summary')}, "
                f"principle: {sum(1 for c in chunks if c['chunk_type'] == 'key_principle')})")

    _save_chunks(chunks, filename, config)

    return chunks