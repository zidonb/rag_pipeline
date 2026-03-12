"""
Step 1 — Reader
Reads a file from disk and returns its path and detected format.
"""

import os
import logging

logger = logging.getLogger(__name__)

SUPPORTED_FORMATS = {
    ".pdf":  "pdf",
    ".docx": "docx",
    ".doc":  "doc",
    ".pptx": "pptx",
    ".xlsx": "xlsx",
    ".xls":  "xls",
    ".txt":  "txt",
}


def read_file(file_path: str, config: dict) -> dict:
    """
    Validates the file exists and detects its format.
    Returns a dict passed downstream to the converter.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    ext        = os.path.splitext(file_path)[1].lower()
    fmt        = SUPPORTED_FORMATS.get(ext, "unknown")

    if fmt == "unknown":
        logger.warning(f"Unsupported format '{ext}' — will attempt Tika fallback")

    logger.debug(f"Read: {file_path} | format: {fmt}")

    return {
        "file_path": file_path,
        "format":    fmt,
        "filename":  os.path.basename(file_path),
    }