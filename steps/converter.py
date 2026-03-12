"""
Step 2 — Converter
Converts a file to markdown text based on its format.
Uses PyMuPDF, python-docx, or plaintext fallback based on config.
"""

import os
import logging
import shutil
from utils.hebrew_utils import is_hebrew_content, clean_text

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# CONVERTERS
# ─────────────────────────────────────────────

def _convert_pdf_pymupdf(file_path: str) -> str:
    import fitz
    doc   = fitz.open(file_path)
    pages = []
    for page in doc:
        text = page.get_text("text",
               flags=fitz.TEXT_PRESERVE_LIGATURES | fitz.TEXT_PRESERVE_WHITESPACE)
        if text.strip():
            pages.append(text.strip())
    doc.close()
    return "\n\n".join(pages)


def _convert_pdf_tika(file_path: str) -> str:
    from tika import parser
    parsed = parser.from_file(file_path)
    return parsed.get("content") or ""


def _convert_docx_mammoth(file_path: str) -> str:
    import mammoth
    with open(file_path, "rb") as f:
        result = mammoth.convert_to_markdown(f)
    return result.value


def _convert_docx_python_docx(file_path: str) -> str:
    from docx import Document
    doc        = Document(file_path)
    paragraphs = []
    for para in doc.paragraphs:
        if para.text.strip():
            # Preserve heading levels as markdown headings
            if para.style.name.startswith("Heading"):
                try:
                    level = int(para.style.name.split()[-1])
                except ValueError:
                    level = 1
                paragraphs.append(f"{'#' * level} {para.text.strip()}")
            else:
                paragraphs.append(para.text.strip())
    return "\n\n".join(paragraphs)


def _convert_docx_tika(file_path: str) -> str:
    from tika import parser
    parsed = parser.from_file(file_path)
    return parsed.get("content") or ""


def _convert_tika(file_path: str) -> str:
    from tika import parser
    parsed = parser.from_file(file_path)
    return parsed.get("content") or ""


def _convert_plaintext(file_path: str) -> str:
    """Last-resort fallback — reads file as plain text."""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


# ─────────────────────────────────────────────
# FAILED FILE HANDLER
# ─────────────────────────────────────────────

def _handle_failed(file_path: str, reason: str, subfolder: str, config: dict) -> None:
    failed_base = config["paths"]["failed_folder"]
    dest        = os.path.join(failed_base, subfolder)
    os.makedirs(dest, exist_ok=True)
    shutil.copy(file_path, os.path.join(dest, os.path.basename(file_path)))
    logger.warning(f"{reason}: {file_path} → copied to {dest}")


# ─────────────────────────────────────────────
# SAVE MARKDOWN
# ─────────────────────────────────────────────

def _save_markdown(text: str, filename: str, config: dict) -> None:
    if not config["paths"]["save_markdown"]:
        return
    md_folder = config["paths"]["markdown_folder"]
    os.makedirs(md_folder, exist_ok=True)
    md_filename = os.path.splitext(filename)[0] + ".md"
    md_path     = os.path.join(md_folder, md_filename)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(text)
    logger.debug(f"Markdown saved: {md_path}")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def convert_to_markdown(raw: dict, config: dict) -> str:
    """
    Converts file to markdown string based on format and config.
    Raises exception on hard fail, logs warning on soft fail.
    """
    file_path  = raw["file_path"]
    fmt        = raw["format"]
    filename   = raw["filename"]
    converters = config["converters"]
    text       = ""

    # ── Select converter ──
    try:
        if fmt == "pdf":
            engine = converters.get("pdf", "pymupdf")
            if engine == "pymupdf":
                text = _convert_pdf_pymupdf(file_path)
            elif engine == "tika":
                text = _convert_pdf_tika(file_path)
            else:
                logger.warning(f"Unknown pdf engine '{engine}' — falling back to pymupdf")
                text = _convert_pdf_pymupdf(file_path)

        elif fmt in ("docx", "doc"):
            engine = converters.get("docx", "python-docx")
            if engine == "mammoth":
                text = _convert_docx_mammoth(file_path)
            elif engine == "python-docx":
                text = _convert_docx_python_docx(file_path)
            elif engine == "tika":
                text = _convert_docx_tika(file_path)
            else:
                logger.warning(f"Unknown docx engine '{engine}' — falling back to python-docx")
                text = _convert_docx_python_docx(file_path)

        elif fmt == "txt":
            text = _convert_plaintext(file_path)

        else:
            # pptx, xlsx, xls, unknown — try tika first, fall back to plaintext
            engine = converters.get("default", "tika")
            if engine == "tika":
                text = _convert_tika(file_path)
            else:
                logger.warning(f"No converter for format '{fmt}' — attempting plaintext fallback")
                text = _convert_plaintext(file_path)

    except Exception as e:
        _handle_failed(file_path, f"Hard fail ({e})", "hard_fails", config)
        raise

    # ── Hard fail: empty result ──
    if not text or not text.strip():
        _handle_failed(file_path, "Hard fail (empty)", "hard_fails", config)
        raise ValueError(f"Empty extraction: {file_path}")

    # ── Soft fail: garbage encoding ──
    if not is_hebrew_content(text):
        _handle_failed(file_path, "Soft fail (garbage encoding)", "soft_fails", config)
        raise ValueError(f"Garbage encoding: {file_path}")

    # ── Success ──
    text = clean_text(text)
    _save_markdown(text, filename, config)
    logger.info(f"Converted: {filename}")
    return text