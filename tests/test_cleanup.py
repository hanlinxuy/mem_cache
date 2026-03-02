"""Tests for data cleanup module.

TDD RED PHASE: These tests define expected behavior.
They will FAIL until cleanup.py is implemented.
"""

import os
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import pytest


# =============================================================================
# Test: cleanup_old_files deletes files older than N days
# =============================================================================
class TestCleanupOldFiles:
    """Test cleanup_old_files function."""

    def test_deletes_files_older_than_retention_period(self, tmp_path):
        """Files older than N days are deleted."""
        from screenmem.cleanup import cleanup_old_files

        # Create test directory structure
        screenshots_dir = tmp_path / "screenshots"
        screenshots_dir.mkdir()
        ocr_texts_dir = tmp_path / "ocr_texts"
        ocr_texts_dir.mkdir()
        summaries_dir = tmp_path / "summaries"
        summaries_dir.mkdir()

        # Create old file (10 days old)
        old_file = screenshots_dir / "old_screenshot.png"
        old_file.write_text("old content")
        old_time = time.time() - (10 * 24 * 60 * 60)  # 10 days ago
        os.utime(old_file, (old_time, old_time))

        # Create recent file (1 day old)
        recent_file = screenshots_dir / "recent_screenshot.png"
        recent_file.write_text("recent content")
        recent_time = time.time() - (1 * 24 * 60 * 60)  # 1 day ago
        os.utime(recent_file, (recent_time, recent_time))

        # Run cleanup with 7-day retention
        cleanup_old_files(tmp_path, days=7)

        # Old file should be deleted
        assert not old_file.exists()
        # Recent file should still exist
        assert recent_file.exists()

    def test_keeps_files_within_retention_period(self, tmp_path):
        """Files within retention period are kept."""
        from screenmem.cleanup import cleanup_old_files

        # Create test directory
        screenshots_dir = tmp_path / "screenshots"
        screenshots_dir.mkdir()

        # Create file that's exactly at retention boundary (6 days old)
        boundary_file = screenshots_dir / "boundary.png"
        boundary_file.write_text("boundary content")
        boundary_time = time.time() - (6 * 24 * 60 * 60)  # 6 days ago
        os.utime(boundary_file, (boundary_time, boundary_time))

        # Run cleanup with 7-day retention
        cleanup_old_files(tmp_path, days=7)

        # File should still exist (within 7 days)
        assert boundary_file.exists()

    def test_handles_empty_directories(self, tmp_path):
        """Cleanup handles empty directories without error."""
        from screenmem.cleanup import cleanup_old_files

        # Create empty directories
        screenshots_dir = tmp_path / "screenshots"
        screenshots_dir.mkdir()
        ocr_texts_dir = tmp_path / "ocr_texts"
        ocr_texts_dir.mkdir()
        summaries_dir = tmp_path / "summaries"
        summaries_dir.mkdir()

        # Should not raise
        cleanup_old_files(tmp_path, days=7)

    def test_handles_missing_directories(self, tmp_path):
        """Cleanup handles missing directories without error."""
        from screenmem.cleanup import cleanup_old_files

        # Don't create any directories
        # Should not raise
        cleanup_old_files(tmp_path, days=7)

    def test_respects_default_retention_of_7_days(self, tmp_path):
        """Default retention is 7 days when days parameter not specified."""
        from screenmem.cleanup import cleanup_old_files

        # Create test directory
        screenshots_dir = tmp_path / "screenshots"
        screenshots_dir.mkdir()

        # Create file that's 8 days old (should be deleted with default 7 days)
        old_file = screenshots_dir / "old.png"
        old_file.write_text("old")
        old_time = time.time() - (8 * 24 * 60 * 60)  # 8 days ago
        os.utime(old_file, (old_time, old_time))

        # Create file that's 5 days old (should be kept)
        recent_file = screenshots_dir / "recent.png"
        recent_file.write_text("recent")
        recent_time = time.time() - (5 * 24 * 60 * 60)  # 5 days ago
        os.utime(recent_file, (recent_time, recent_time))

        # Run cleanup with default (no days parameter)
        cleanup_old_files(tmp_path)

        # Old file should be deleted
        assert not old_file.exists()
        # Recent file should still exist
        assert recent_file.exists()

    def test_works_with_custom_retention_days(self, tmp_path):
        """Retention period is configurable."""
        from screenmem.cleanup import cleanup_old_files

        # Create test directory
        screenshots_dir = tmp_path / "screenshots"
        screenshots_dir.mkdir()

        # Create file that's 5 days old
        file_5_days = screenshots_dir / "five_days.png"
        file_5_days.write_text("5 days")
        time_5_days = time.time() - (5 * 24 * 60 * 60)
        os.utime(file_5_days, (time_5_days, time_5_days))

        # Create file that's 15 days old
        file_15_days = screenshots_dir / "fifteen_days.png"
        file_15_days.write_text("15 days")
        time_15_days = time.time() - (15 * 24 * 60 * 60)
        os.utime(file_15_days, (time_15_days, time_15_days))

        # Run cleanup with 10-day retention
        cleanup_old_files(tmp_path, days=10)

        # 5-day old file should be kept
        assert file_5_days.exists()
        # 15-day old file should be deleted
        assert not file_15_days.exists()

    def test_cleans_multiple_directories(self, tmp_path):
        """Cleanup processes screenshots, ocr_texts, and summaries directories."""
        from screenmem.cleanup import cleanup_old_files

        # Create all three directories
        screenshots_dir = tmp_path / "screenshots"
        screenshots_dir.mkdir()
        ocr_texts_dir = tmp_path / "ocr_texts"
        ocr_texts_dir.mkdir()
        summaries_dir = tmp_path / "summaries"
        summaries_dir.mkdir()

        # Create old files in each directory
        old_screenshot = screenshots_dir / "old.png"
        old_screenshot.write_text("old")
        old_time = time.time() - (10 * 24 * 60 * 60)
        os.utime(old_screenshot, (old_time, old_time))

        old_ocr = ocr_texts_dir / "old.txt"
        old_ocr.write_text("old")
        os.utime(old_ocr, (old_time, old_time))

        old_summary = summaries_dir / "old.txt"
        old_summary.write_text("old")
        os.utime(old_summary, (old_time, old_time))

        # Run cleanup
        cleanup_old_files(tmp_path, days=7)

        # All old files should be deleted
        assert not old_screenshot.exists()
        assert not old_ocr.exists()
        assert not old_summary.exists()


# =============================================================================
# Test: Protected directories are not cleaned
# =============================================================================
class TestProtectedDirectories:
    """Test that protected directories are not cleaned."""

    def test_does_not_delete_user_profile_directory(self, tmp_path):
        """user_profile directory is never deleted."""
        from screenmem.cleanup import cleanup_old_files

        # Create user_profile directory with files
        user_profile_dir = tmp_path / "user_profile"
        user_profile_dir.mkdir()
        user_file = user_profile_dir / "profile.json"
        user_file.write_text('{"name": "test"}')
        old_time = time.time() - (10 * 24 * 60 * 60)
        os.utime(user_file, (old_time, old_time))

        # Run cleanup
        cleanup_old_files(tmp_path, days=7)

        # user_profile directory and file should still exist
        assert user_profile_dir.exists()
        assert user_file.exists()

    def test_does_not_delete_chroma_db_directory(self, tmp_path):
        """chroma_db directory is never deleted."""
        from screenmem.cleanup import cleanup_old_files

        # Create chroma_db directory with files
        chroma_db_dir = tmp_path / "chroma_db"
        chroma_db_dir.mkdir()
        chroma_file = chroma_db_dir / "index"
        chroma_file.write_text("chroma data")
        old_time = time.time() - (10 * 24 * 60 * 60)
        os.utime(chroma_file, (old_time, old_time))

        # Run cleanup
        cleanup_old_files(tmp_path, days=7)

        # chroma_db directory and file should still exist
        assert chroma_db_dir.exists()
        assert chroma_file.exists()

    def test_only_cleans_allowed_directories(self, tmp_path):
        """Only screenshots, ocr_texts, and summaries are cleaned."""
        from screenmem.cleanup import cleanup_old_files

        # Create multiple directories
        screenshots_dir = tmp_path / "screenshots"
        screenshots_dir.mkdir()
        ocr_texts_dir = tmp_path / "ocr_texts"
        ocr_texts_dir.mkdir()
        summaries_dir = tmp_path / "summaries"
        summaries_dir.mkdir()
        user_profile_dir = tmp_path / "user_profile"
        user_profile_dir.mkdir()
        chroma_db_dir = tmp_path / "chroma_db"
        chroma_db_dir.mkdir()
        other_dir = tmp_path / "other"
        other_dir.mkdir()

        # Create old files in each
        old_time = time.time() - (10 * 24 * 60 * 60)

        ss_file = screenshots_dir / "old.png"
        ss_file.write_text("old")
        os.utime(ss_file, (old_time, old_time))

        ocr_file = ocr_texts_dir / "old.txt"
        ocr_file.write_text("old")
        os.utime(ocr_file, (old_time, old_time))

        sum_file = summaries_dir / "old.txt"
        sum_file.write_text("old")
        os.utime(sum_file, (old_time, old_time))

        up_file = user_profile_dir / "old.txt"
        up_file.write_text("old")
        os.utime(up_file, (old_time, old_time))

        cd_file = chroma_db_dir / "old.txt"
        cd_file.write_text("old")
        os.utime(cd_file, (old_time, old_time))

        other_file = other_dir / "old.txt"
        other_file.write_text("old")
        os.utime(other_file, (old_time, old_time))

        # Run cleanup
        cleanup_old_files(tmp_path, days=7)

        # Only allowed directories should be cleaned
        assert not ss_file.exists()  # screenshots - cleaned
        assert not ocr_file.exists()  # ocr_texts - cleaned
        assert not sum_file.exists()  # summaries - cleaned
        assert up_file.exists()  # user_profile - protected
        assert cd_file.exists()  # chroma_db - protected
        assert other_file.exists()  # other - not cleaned
