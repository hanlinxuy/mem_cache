"""Tests for markdown summary and user profile module."""

import os
import shutil
import tempfile
from datetime import date, datetime
from pathlib import Path

import pytest


class TestGenerateSummary:
    """Tests for generate_summary function."""

    def test_creates_hourly_markdown_file(self, tmp_path):
        """Verify generate_summary creates markdown file for hourly summary."""
        from screenmem.markdown import generate_summary

        test_date = date(2025, 2, 28)
        test_hour = 14
        contents = {
            "summary": "User worked on Python code",
            "ocr_texts": ["def hello():", "import pytest"],
            "app": "VS Code",
            "url": None,
        }

        # Create a mock config with tmp_path
        result_path = generate_summary(
            test_date, test_hour, contents, base_dir=tmp_path
        )

        assert result_path.exists()
        assert result_path.suffix == ".md"

    def test_markdown_contains_summary_content(self, tmp_path):
        """Verify generated markdown contains summary content."""
        from screenmem.markdown import generate_summary

        test_date = date(2025, 2, 28)
        test_hour = 10
        contents = {
            "summary": "Working on machine learning project",
            "ocr_texts": ["import torch", "model = nn.Sequential"],
            "app": "PyCharm",
            "url": None,
        }

        result_path = generate_summary(
            test_date, test_hour, contents, base_dir=tmp_path
        )

        content = result_path.read_text()
        assert "Working on machine learning project" in content
        assert "10:00" in content or "10:00 - 11:00" in content

    def test_creates_dated_directory(self, tmp_path):
        """Verify creates data/summaries/YYYY-MM-DD/ directory."""
        from screenmem.markdown import generate_summary

        test_date = date(2025, 2, 28)
        test_hour = 9
        contents = {
            "summary": "Morning standup",
            "ocr_texts": [],
            "app": "Slack",
            "url": None,
        }

        generate_summary(test_date, test_hour, contents, base_dir=tmp_path)

        expected_dir = tmp_path / "summaries" / "2025-02-28"
        assert expected_dir.exists()
        assert expected_dir.is_dir()

    def test_includes_ocr_texts_in_markdown(self, tmp_path):
        """Verify OCR texts are included in generated markdown."""
        from screenmem.markdown import generate_summary

        test_date = date(2025, 2, 28)
        test_hour = 15
        contents = {
            "summary": "Coding session",
            "ocr_texts": ["def process_data():", "return result"],
            "app": "Terminal",
            "url": None,
        }

        result_path = generate_summary(
            test_date, test_hour, contents, base_dir=tmp_path
        )

        content = result_path.read_text()
        assert "def process_data():" in content
        assert "return result" in content

    def test_includes_app_info(self, tmp_path):
        """Verify app information is included in generated markdown."""
        from screenmem.markdown import generate_summary

        test_date = date(2025, 2, 28)
        test_hour = 11
        contents = {
            "summary": "Browsing documentation",
            "ocr_texts": [],
            "app": "Safari",
            "url": "https://docs.python.org",
        }

        result_path = generate_summary(
            test_date, test_hour, contents, base_dir=tmp_path
        )

        content = result_path.read_text()
        assert "Safari" in content
        assert "https://docs.python.org" in content


class TestUpdateUserProfile:
    """Tests for update_user_profile function."""

    def test_creates_user_profile_markdown(self, tmp_path):
        """Verify update_user_profile creates markdown profile."""
        from screenmem.markdown import update_user_profile

        analysis_data = {
            "active_hours": {"09:00": 5, "10:00": 8, "14:00": 6},
            "content_categories": {
                "work": 60,
                "learning": 20,
                "entertainment": 15,
                "social": 5,
            },
            "common_apps": {"VS Code": 10, "Safari": 5, "Terminal": 3},
            "focus_metrics": {
                "avg_screen_changes_per_hour": 45,
                "total_screenshots": 100,
            },
            "interest_tags": ["python", "machine learning", "web development"],
        }

        result_path = update_user_profile(analysis_data, base_dir=tmp_path)

        assert result_path.exists()
        assert result_path.name == "profile.md"

    def test_profile_contains_active_hours(self, tmp_path):
        """Verify user profile includes active hours analysis."""
        from screenmem.markdown import update_user_profile

        analysis_data = {
            "active_hours": {"09:00": 5, "10:00": 8, "14:00": 6},
            "content_categories": {
                "work": 50,
                "learning": 30,
                "entertainment": 10,
                "social": 10,
            },
            "common_apps": {"Chrome": 5},
            "focus_metrics": {
                "avg_screen_changes_per_hour": 50,
                "total_screenshots": 50,
            },
            "interest_tags": ["coding"],
        }

        update_user_profile(analysis_data, base_dir=tmp_path)

        profile_path = tmp_path / "user_profile" / "profile.md"
        content = profile_path.read_text()
        assert "Active Hours" in content
        assert "09:00" in content
        assert "10:00" in content

    def test_profile_contains_content_categories(self, tmp_path):
        """Verify user profile includes content categories."""
        from screenmem.markdown import update_user_profile

        analysis_data = {
            "active_hours": {},
            "content_categories": {
                "work": 60,
                "learning": 20,
                "entertainment": 15,
                "social": 5,
            },
            "common_apps": {},
            "focus_metrics": {"avg_screen_changes_per_hour": 0, "total_screenshots": 0},
            "interest_tags": [],
        }

        update_user_profile(analysis_data, base_dir=tmp_path)

        profile_path = tmp_path / "user_profile" / "profile.md"
        content = profile_path.read_text()
        assert "Content Categories" in content
        assert "work" in content.lower()
        assert "learning" in content.lower()
        assert "entertainment" in content.lower()
        assert "social" in content.lower()

    def test_profile_contains_common_apps(self, tmp_path):
        """Verify user profile includes common apps/websites."""
        from screenmem.markdown import update_user_profile

        analysis_data = {
            "active_hours": {},
            "content_categories": {},
            "common_apps": {"VS Code": 15, "Safari": 10, "Slack": 8, "Terminal": 5},
            "focus_metrics": {"avg_screen_changes_per_hour": 0, "total_screenshots": 0},
            "interest_tags": [],
        }

        update_user_profile(analysis_data, base_dir=tmp_path)

        profile_path = tmp_path / "user_profile" / "profile.md"
        content = profile_path.read_text()
        assert "Common Apps" in content
        assert "VS Code" in content
        assert "Safari" in content
        assert "Slack" in content

    def test_profile_contains_focus_metrics(self, tmp_path):
        """Verify user profile includes focus metrics."""
        from screenmem.markdown import update_user_profile

        analysis_data = {
            "active_hours": {},
            "content_categories": {},
            "common_apps": {},
            "focus_metrics": {
                "avg_screen_changes_per_hour": 42,
                "total_screenshots": 150,
            },
            "interest_tags": [],
        }

        update_user_profile(analysis_data, base_dir=tmp_path)

        profile_path = tmp_path / "user_profile" / "profile.md"
        content = profile_path.read_text()
        assert "Focus Metrics" in content
        assert "42" in content
        assert "150" in content

    def test_profile_contains_interest_tags(self, tmp_path):
        """Verify user profile includes interest tags from OCR text."""
        from screenmem.markdown import update_user_profile

        analysis_data = {
            "active_hours": {},
            "content_categories": {},
            "common_apps": {},
            "focus_metrics": {"avg_screen_changes_per_hour": 0, "total_screenshots": 0},
            "interest_tags": [
                "python",
                "react",
                "docker",
                "kubernetes",
                "machine learning",
            ],
        }

        update_user_profile(analysis_data, base_dir=tmp_path)

        profile_path = tmp_path / "user_profile" / "profile.md"
        content = profile_path.read_text()
        assert "Interest Tags" in content
        assert "python" in content
        assert "react" in content
        assert "docker" in content

    def test_creates_user_profile_directory(self, tmp_path):
        """Verify creates data/user_profile/ directory."""
        from screenmem.markdown import update_user_profile

        analysis_data = {
            "active_hours": {},
            "content_categories": {},
            "common_apps": {},
            "focus_metrics": {"avg_screen_changes_per_hour": 0, "total_screenshots": 0},
            "interest_tags": [],
        }

        update_user_profile(analysis_data, base_dir=tmp_path)

        expected_dir = tmp_path / "user_profile"
        assert expected_dir.exists()
        assert expected_dir.is_dir()

    def test_profile_updates_existing_profile(self, tmp_path):
        """Verify updating profile preserves and updates existing data."""
        from screenmem.markdown import update_user_profile

        # First update
        data1 = {
            "active_hours": {"09:00": 5},
            "content_categories": {"work": 100},
            "common_apps": {"VS Code": 5},
            "focus_metrics": {
                "avg_screen_changes_per_hour": 30,
                "total_screenshots": 30,
            },
            "interest_tags": ["python"],
        }
        update_user_profile(data1, base_dir=tmp_path)

        # Second update with more data
        data2 = {
            "active_hours": {"09:00": 5, "10:00": 8},
            "content_categories": {"work": 70, "learning": 30},
            "common_apps": {"VS Code": 10, "Safari": 5},
            "focus_metrics": {
                "avg_screen_changes_per_hour": 45,
                "total_screenshots": 80,
            },
            "interest_tags": ["python", "machine learning"],
        }
        result_path = update_user_profile(data2, base_dir=tmp_path)

        # Profile should exist and contain updated data
        assert result_path.exists()
        content = result_path.read_text()
        assert "10:00" in content  # New hour added
        assert "learning" in content.lower()  # New category
        assert "machine learning" in content  # New tag


class TestDirectoryCreation:
    """Tests for directory creation functionality."""

    def test_summaries_directory_created(self, tmp_path):
        """Verify summaries directory is created."""
        from screenmem.markdown import generate_summary

        test_date = date(2025, 2, 28)
        test_hour = 12
        contents = {"summary": "Test", "ocr_texts": [], "app": "Test", "url": None}

        generate_summary(test_date, test_hour, contents, base_dir=tmp_path)

        summaries_dir = tmp_path / "summaries"
        assert summaries_dir.exists()
        assert summaries_dir.is_dir()

    def test_user_profile_directory_created(self, tmp_path):
        """Verify user_profile directory is created."""
        from screenmem.markdown import update_user_profile

        analysis_data = {
            "active_hours": {},
            "content_categories": {},
            "common_apps": {},
            "focus_metrics": {"avg_screen_changes_per_hour": 0, "total_screenshots": 0},
            "interest_tags": [],
        }

        update_user_profile(analysis_data, base_dir=tmp_path)

        user_profile_dir = tmp_path / "user_profile"
        assert user_profile_dir.exists()
        assert user_profile_dir.is_dir()
