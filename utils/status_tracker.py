"""
Status Tracker — tracks processing state of each file.

# !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# POC IMPLEMENTATION — USES CSV FILE FOR STATUS TRACKING
# MUST BE REPLACED WITH A LIGHTWEIGHT DB (e.g. SQLite)
# BEFORE MOVING TO PRODUCTION OR PROCESSING LARGE VOLUMES
# !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
"""

import csv
import os
from datetime import datetime

STATUS_FILE = "pipeline_status.csv"
FIELDNAMES  = ["file_path", "status", "reason", "timestamp"]


def _read_all() -> dict:
    """Read all records from CSV into a dict keyed by file_path."""
    if not os.path.exists(STATUS_FILE):
        return {}
    with open(STATUS_FILE, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return {row["file_path"]: row for row in reader}


def _write_all(records: dict) -> None:
    """Write all records back to CSV."""
    with open(STATUS_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(records.values())


def _upsert(file_path: str, status: str, reason: str = "") -> None:
    """Insert or update a record for the given file."""
    records = _read_all()
    records[file_path] = {
        "file_path": file_path,
        "status":    status,
        "reason":    reason,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    _write_all(records)


def mark_started(file_path: str) -> None:
    """Mark a file as started processing."""
    _upsert(file_path, "started")


def mark_completed(file_path: str) -> None:
    """Mark a file as successfully completed."""
    _upsert(file_path, "completed")


def mark_failed(file_path: str, reason: str) -> None:
    """Mark a file as failed with a reason."""
    _upsert(file_path, "failed", reason)


def is_already_processed(file_path: str) -> bool:
    """
    Check if a file was already successfully completed.
    Used for idempotency — skip files already processed.
    """
    records = _read_all()
    record  = records.get(file_path)
    return record is not None and record["status"] == "completed"