"""Tests for configuration management module.

TDD RED PHASE: These tests define expected behavior.
They will FAIL until config.py is implemented.
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml


# =============================================================================
# Test: Config can be loaded from config.yaml
# =============================================================================
class TestConfigLoading:
    """Test configuration loading from YAML file."""

    def test_load_config_from_yaml_file(self, tmp_path):
        """Config can be loaded from config.yaml when it exists."""
        # Create a temporary config.yaml
        config_file = tmp_path / "config.yaml"
        config_data = {
            "screenshot": {
                "interval_seconds": 30,
                "monitor": 0,
                "format": "png",
            },
            "retention": {
                "days": 14,
                "max_screenshots": 500,
            },
            "ocr": {
                "enabled": True,
                "language": "eng",
            },
            "summaries": {
                "enabled": True,
                "interval_screenshots": 5,
            },
            "storage": {
                "screenshots_dir": "data/screenshots",
                "ocr_texts_dir": "data/ocr_texts",
                "summaries_dir": "data/summaries",
                "user_profile_dir": "data/user_profile",
                "chroma_db_dir": "data/chroma_db",
            },
            "embedding": {
                "model": "sentence-transformers/all-MiniLM-L6-v2",
                "device": "cpu",
            },
            "llm": {
                "provider": "openai",
                "model": "gpt-4",
                "api_key_env": "OPENAI_API_KEY",
            },
            "search": {
                "top_k": 5,
                "min_similarity": 0.5,
            },
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        # Import and call load_config
        from screenmem.config import load_config

        config = load_config(config_path=config_file)

        assert config.screenshot.interval_seconds == 30
        assert config.retention.days == 14

    def test_load_config_from_project_root(self):
        """Config can be loaded from project root config.yaml."""
        from screenmem.config import load_config

        config = load_config()

        # Should load from config.yaml in project root
        assert config is not None
        assert config.screenshot.interval_seconds > 0


# =============================================================================
# Test: Default values work when config file is missing
# =============================================================================
class TestDefaultValues:
    """Test default values when config file is missing or incomplete."""

    def test_defaults_when_no_config_file(self, tmp_path):
        """Default values are used when config file doesn't exist."""
        from screenmem.config import Config, load_config

        # Create empty config directory
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()

        config = load_config(config_path=empty_dir / "nonexistent.yaml")

        # Should have default values
        assert config.screenshot.interval_seconds == 60  # default
        assert config.retention.days == 7  # default

    def test_defaults_for_missing_sections(self, tmp_path):
        """Default values are used for missing config sections."""
        from screenmem.config import load_config

        # Create minimal config (only has screenshot)
        config_file = tmp_path / "config.yaml"
        config_data = {
            "screenshot": {
                "interval_seconds": 30,
            }
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        config = load_config(config_path=config_file)

        # Missing sections should have defaults
        assert config.retention.days == 7  # default
        assert config.ocr.enabled is True  # default


# =============================================================================
# Test: Config validation works
# =============================================================================
class TestConfigValidation:
    """Test configuration validation."""

    def test_interval_must_be_positive(self, tmp_path):
        """Validation fails when interval is not positive."""
        from screenmem.config import load_config

        config_file = tmp_path / "config.yaml"
        config_data = {
            "screenshot": {
                "interval_seconds": -5,  # Invalid: negative
            }
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        with pytest.raises(ValueError, match="interval.*must be positive"):
            load_config(config_path=config_file)

    def test_retention_days_must_be_positive(self, tmp_path):
        """Validation fails when retention days is not positive."""
        from screenmem.config import load_config

        config_file = tmp_path / "config.yaml"
        config_data = {
            "retention": {
                "days": 0,  # Invalid: zero
            }
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        with pytest.raises(ValueError, match="days.*must be positive"):
            load_config(config_path=config_file)

    def test_top_k_must_be_positive(self, tmp_path):
        """Validation fails when top_k is not positive."""
        from screenmem.config import load_config

        config_file = tmp_path / "config.yaml"
        config_data = {
            "search": {
                "top_k": -1,  # Invalid: negative
            }
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        with pytest.raises(ValueError, match="top_k.*must be positive"):
            load_config(config_path=config_file)


# =============================================================================
# Test: Config values are accessible
# =============================================================================
class TestConfigAccess:
    """Test that config values are accessible via attribute access."""

    def test_screenshot_config_accessible(self):
        """Screenshot config values are accessible."""
        from screenmem.config import load_config

        config = load_config()

        # Should be able to access nested attributes
        assert hasattr(config, "screenshot")
        assert hasattr(config.screenshot, "interval_seconds")
        assert hasattr(config.screenshot, "monitor")
        assert hasattr(config.screenshot, "format")

    def test_retention_config_accessible(self):
        """Retention config values are accessible."""
        from screenmem.config import load_config

        config = load_config()

        assert hasattr(config, "retention")
        assert hasattr(config.retention, "days")
        assert hasattr(config.retention, "max_screenshots")

    def test_storage_config_accessible(self):
        """Storage config values are accessible."""
        from screenmem.config import load_config

        config = load_config()

        assert hasattr(config, "storage")
        assert hasattr(config.storage, "screenshots_dir")
        assert hasattr(config.storage, "chroma_db_dir")

    def test_ocr_config_accessible(self):
        """OCR config values are accessible."""
        from screenmem.config import load_config

        config = load_config()

        assert hasattr(config, "ocr")
        assert hasattr(config.ocr, "enabled")
        assert hasattr(config.ocr, "language")

    def test_embedding_config_accessible(self):
        """Embedding config values are accessible."""
        from screenmem.config import load_config

        config = load_config()

        assert hasattr(config, "embedding")
        assert hasattr(config.embedding, "model")
        assert hasattr(config.embedding, "device")

    def test_llm_config_accessible(self):
        """LLM config values are accessible."""
        from screenmem.config import load_config

        config = load_config()

        assert hasattr(config, "llm")
        assert hasattr(config.llm, "provider")
        assert hasattr(config.llm, "model")

    def test_search_config_accessible(self):
        """Search config values are accessible."""
        from screenmem.config import load_config

        config = load_config()

        assert hasattr(config, "search")
        assert hasattr(config.search, "top_k")
        assert hasattr(config.search, "min_similarity")


# =============================================================================
# Test: Config dataclass structure
# =============================================================================
class TestConfigDataclass:
    """Test that config uses proper dataclass/pydantic structure."""

    def test_config_is_dataclass(self):
        """Config should be a dataclass or pydantic model."""
        from screenmem.config import Config, load_config

        config = load_config()

        # Should be an instance of Config
        assert isinstance(config, Config)

    def test_screenshot_is_dataclass(self):
        """Screenshot config should be a dataclass."""
        from screenmem.config import ScreenshotConfig, load_config

        config = load_config()

        assert isinstance(config.screenshot, ScreenshotConfig)

    def test_retention_is_dataclass(self):
        """Retention config should be a dataclass."""
        from screenmem.config import RetentionConfig, load_config

        config = load_config()

        assert isinstance(config.retention, RetentionConfig)
