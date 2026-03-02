"""Configuration management module.

Provides dataclass-based config models with YAML loading,
default values, and validation.
"""

from dataclasses import MISSING, dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


# =============================================================================
# Dataclass Models
# =============================================================================


@dataclass
class ScreenshotConfig:
    """Screenshot capture settings."""

    interval_seconds: int = 60
    monitor: int = 0
    format: str = "png"


@dataclass
class RetentionConfig:
    """Data retention settings."""

    days: int = 7
    max_screenshots: int = 1000


@dataclass
class OCRConfig:
    """OCR settings."""

    enabled: bool = True
    language: str = "eng"


@dataclass
class SummariesConfig:
    """LLM summarization settings."""

    enabled: bool = True
    interval_screenshots: int = 10


@dataclass
class StorageConfig:
    """Storage directory paths."""

    screenshots_dir: str = "data/screenshots"
    ocr_texts_dir: str = "data/ocr_texts"
    summaries_dir: str = "data/summaries"
    user_profile_dir: str = "data/user_profile"
    chroma_db_dir: str = "data/chroma_db"


@dataclass
class EmbeddingConfig:
    """Embedding model settings."""

    model: str = "sentence-transformers/all-MiniLM-L6-v2"
    device: str = "cpu"


@dataclass
class LLMConfig:
    """LLM provider settings."""

    provider: str = "openai"
    model: str = "gpt-4"
    api_key_env: str = "OPENAI_API_KEY"


@dataclass
class SearchConfig:
    """Search settings."""

    top_k: int = 5
    min_similarity: float = 0.5


@dataclass
class Config:
    """Main application configuration."""

    screenshot: ScreenshotConfig = field(default_factory=ScreenshotConfig)
    retention: RetentionConfig = field(default_factory=RetentionConfig)
    ocr: OCRConfig = field(default_factory=OCRConfig)
    summaries: SummariesConfig = field(default_factory=SummariesConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    embedding: EmbeddingConfig = field(default_factory=EmbeddingConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    search: SearchConfig = field(default_factory=SearchConfig)


# =============================================================================
# Validation
# =============================================================================


def validate_config(config: Config) -> None:
    """Validate configuration values.

    Args:
        config: Configuration to validate.

    Raises:
        ValueError: If any config values are invalid.
    """
    if config.screenshot.interval_seconds <= 0:
        raise ValueError(
            f"screenshot.interval_seconds must be positive, got {config.screenshot.interval_seconds}"
        )

    if config.retention.days <= 0:
        raise ValueError(
            f"retention.days must be positive, got {config.retention.days}"
        )

    if config.retention.max_screenshots <= 0:
        raise ValueError(
            f"retention.max_screenshots must be positive, got {config.retention.max_screenshots}"
        )

    if config.summaries.interval_screenshots <= 0:
        raise ValueError(
            f"summaries.interval_screenshots must be positive, got {config.summaries.interval_screenshots}"
        )

    if config.search.top_k <= 0:
        raise ValueError(f"search.top_k must be positive, got {config.search.top_k}")

    if not 0.0 <= config.search.min_similarity <= 1.0:
        raise ValueError(
            f"search.min_similarity must be between 0 and 1, got {config.search.min_similarity}"
        )


# =============================================================================
# Loading
# =============================================================================


def _dict_to_dataclass(data: Dict[str, Any], dataclass_type: type) -> Any:
    """Convert a dictionary to a dataclass instance.

    Args:
        data: Dictionary with config values.
        dataclass_type: Target dataclass type.

    Returns:
        Instance of the dataclass with merged values.
    """
    # Get field info from dataclass
    fields_info = dataclass_type.__dataclass_fields__

    # Get defaults using default_factory
    defaults = {}
    for name, f in fields_info.items():
        if f.default_factory is not MISSING:
            defaults[name] = f.default_factory()
        else:
            defaults[name] = f.default

    # Nested dataclass types
    nested_types = (
        ScreenshotConfig,
        RetentionConfig,
        OCRConfig,
        SummariesConfig,
        StorageConfig,
        EmbeddingConfig,
        LLMConfig,
        SearchConfig,
    )

    # Merge with provided data
    merged: Dict[str, Any] = {}
    for name, default in defaults.items():
        # Check if this field is a nested dataclass
        if isinstance(default, nested_types):
            if name in data and isinstance(data[name], dict):
                merged[name] = _dict_to_dataclass(data[name], type(default))
            else:
                merged[name] = default
        else:
            merged[name] = data.get(name, default)

    return dataclass_type(**merged)


def load_config(config_path: Optional[Path] = None) -> Config:
    """Load configuration from YAML file.

    Args:
        config_path: Path to config.yaml. If None, loads from project root.

    Returns:
        Validated configuration instance.

    Raises:
        ValueError: If configuration values are invalid.
    """
    # Determine config path
    if config_path is None:
        # Try project root first
        project_root = Path(__file__).parent.parent.parent
        config_path = project_root / "config.yaml"

    # Load YAML if file exists
    if config_path.exists():
        with open(config_path, "r") as f:
            data = yaml.safe_load(f) or {}
    else:
        data = {}

    # Convert to Config dataclass with defaults
    config = _dict_to_dataclass(data, Config)

    # Validate
    validate_config(config)

    return config
