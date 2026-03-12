"""
Utility — JSON Splitter
Splits a full feature extraction dict into metadata and features dicts.
Metadata keys are predefined — everything else goes to features.
"""

METADATA_KEYS = [
    "ruling_id",
    "ruling_date",
    "issued_by",
    "tax_officer",
    "language",
    "subject",
    "parties_count",
    "parties",
]


def split_features(full: dict) -> tuple[dict, dict]:
    """
    Splits a full extraction dict into (metadata, features).
    metadata — predefined keys only (see METADATA_KEYS)
    features — all remaining keys
    """
    metadata = {k: full.get(k) for k in METADATA_KEYS}
    features = {k: v for k, v in full.items() if k not in METADATA_KEYS}
    return metadata, features
