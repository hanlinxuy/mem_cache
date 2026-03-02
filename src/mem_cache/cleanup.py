"""Data cleanup module for managing old files.

Provides functionality to clean up old screenshots, OCR texts, and summaries
based on a configurable retention period.
"""

import os
import time
from pathlib import Path
from typing import List


# Directories to clean (relative to base_dir)
CLEAN_DIRECTORIES = [
    "screenshots",
    "ocr_texts",
    "summaries",
]

# Protected directories that should never be cleaned
PROTECTED_DIRECTORIES = [
    "user_profile",
    "chroma_db",
]


def cleanup_old_files(base_dir: Path, days: int = 7) -> List[Path]:
    """Delete files older than N days from cleanup directories.

    Cleans screenshots, ocr_texts, and summaries directories while
    preserving user_profile and chroma_db directories.

    Args:
        base_dir: Base directory containing data subdirectories.
        days: Retention period in days. Files older than this will be deleted.
            Defaults to 7.

    Returns:
        List of deleted file paths.

    Raises:
        ValueError: If days is not positive.
    """
    if days <= 0:
        raise ValueError(f"days must be positive, got {days}")

    deleted_files: List[Path] = []
    current_time = time.time()
    cutoff_time = current_time - (days * 24 * 60 * 60)

    # Only clean the allowed directories
    for dir_name in CLEAN_DIRECTORIES:
        dir_path = base_dir / dir_name

        # Skip if directory doesn't exist
        if not dir_path.exists():
            continue

        # Skip if it's not a directory
        if not dir_path.is_dir():
            continue

        # Iterate through files in the directory
        for file_path in dir_path.iterdir():
            if not file_path.is_file():
                continue

            # Get file modification time
            try:
                file_mtime = file_path.stat().st_mtime
            except OSError:
                continue

            # Delete if older than cutoff
            if file_mtime < cutoff_time:
                try:
                    file_path.unlink()
                    deleted_files.append(file_path)
                except OSError:
                    # Skip files that can't be deleted
                    continue

    return deleted_files
