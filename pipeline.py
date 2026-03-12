"""
ITA RAG Pipeline — Main Orchestrator
Runs the full ingestion pipeline for a single file or a folder of files.
"""

import os
import logging
import yaml
from steps.reader           import read_file
from steps.converter        import convert_to_markdown
from steps.feature_extraction import extract_features
from steps.pre_chunk        import pre_chunk
from steps.chunker          import chunk
from steps.post_chunk       import post_chunk
from steps.embedder         import embed
from steps.indexer          import index
from utils.status_tracker   import mark_started, mark_completed, mark_failed, is_already_processed


def load_config(config_path: str = "config.yaml") -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logging(config: dict) -> logging.Logger:
    logs_folder = config["paths"]["logs_folder"]
    os.makedirs(logs_folder, exist_ok=True)

    log_level = getattr(logging, config["logging"]["level"].upper(), logging.INFO)

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler(),                                      # terminal
            logging.FileHandler(os.path.join(logs_folder, "pipeline.log"), encoding="utf-8")  # file
        ]
    )
    return logging.getLogger(__name__)


def process_file(file_path: str, config: dict, logger: logging.Logger) -> None:
    """
    Runs the full pipeline for a single file.
    """
    logger.info(f"Starting: {file_path}")

    # ── Idempotency check ──
    if is_already_processed(file_path):
        logger.info(f"Skipping (already processed): {file_path}")
        return

    mark_started(file_path)

    try:
        # Step 1 — Read
        raw = read_file(file_path, config)
        logger.info(f"Read OK: {file_path}")

        # Step 2 — Convert to markdown
        markdown = convert_to_markdown(raw, config)
        logger.info(f"Converted OK: {file_path}")

        # Step 3 — Feature extraction
        metadata, features = extract_features(markdown, config, filename=raw["filename"])
        logger.info(f"Features extracted OK: {file_path}")

        # Step 4 — Pre-chunk processing
        processed = pre_chunk(markdown, features, config)
        logger.info(f"Pre-chunk OK: {file_path}")

        # Step 5 — Chunk
        chunks = chunk(metadata, features, config, filename=raw["filename"])
        logger.info(f"Chunked OK: {file_path} → {len(chunks)} chunks")

        # Step 6 — Post-chunk
        chunks = post_chunk(chunks, config)
        logger.info(f"Post-chunk OK: {file_path}")

        # Step 7 — Embed
        chunks = embed(chunks, config)
        logger.info(f"Embedded OK: {file_path}")

        # Step 8 — Index
        if not config["pipeline"]["dry_run"]:
            index(chunks, config)
            logger.info(f"Indexed OK: {file_path}")
        else:
            logger.info(f"Dry run — skipping index: {file_path}")

        mark_completed(file_path)
        logger.info(f"Done: {file_path}")

    except Exception as e:
        mark_failed(file_path, str(e))
        logger.error(f"Failed: {file_path} — {e}")

        # Copy to failed folder
        failed_folder = os.path.join(config["paths"]["failed_folder"], "pipeline_fails")
        os.makedirs(failed_folder, exist_ok=True)
        import shutil
        shutil.copy(file_path, os.path.join(failed_folder, os.path.basename(file_path)))



def run(config_path: str = "config.yaml") -> None:
    """
    Entry point — runs single file or bulk based on config.
    """
    config = load_config(config_path)
    logger = setup_logging(config)

    single_file = config["pipeline"]["single_file"]
    bulk_folder = config["pipeline"]["bulk_folder"]

    if single_file and bulk_folder:
        logger.warning("Both single_file and bulk_folder are set — running single_file only. Set the other to null.")

    if single_file:
        # ── Single file mode ──
        process_file(single_file, config, logger)

    elif bulk_folder:
        # ── Bulk mode ──
        files = [
            os.path.join(bulk_folder, f)
            for f in os.listdir(bulk_folder)
            if os.path.isfile(os.path.join(bulk_folder, f))
        ]
        logger.info(f"Bulk mode: {len(files)} files found in {bulk_folder}")
        for file_path in files:
            process_file(file_path, config, logger)

    else:
        logger.error("No input specified. Set pipeline.single_file or pipeline.bulk_folder in config.yaml")


if __name__ == "__main__":
    run()