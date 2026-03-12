"""
Hebrew text utilities.
"""


def is_hebrew_content(text: str, threshold: float = 0.1) -> bool:
    """
    Returns True if at least `threshold` (default 10%) of
    non-whitespace characters are Hebrew.
    Used to detect garbage encoding in extracted text.
    """
    if not text:
        return False
    hebrew_chars = sum(1 for c in text if '\u05d0' <= c <= '\u05ea')
    total_chars  = len([c for c in text if c.strip()])
    if total_chars == 0:
        return False
    return (hebrew_chars / total_chars) >= threshold


def clean_text(text: str) -> str:
    """
    Basic text cleanup — removes excessive whitespace and blank lines.
    """
    import re
    text = re.sub(r'\n{3,}', '\n\n', text.strip())
    return text