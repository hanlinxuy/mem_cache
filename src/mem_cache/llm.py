"""LLM summarization module.

Provides OpenAI API integration for text summarization with retry logic.
"""

import os
import time
from typing import Optional

from openai import OpenAI


# =============================================================================
# Exceptions
# =============================================================================


class LLMSummarizationError(Exception):
    """Base exception for LLM summarization errors."""

    pass


class APIKeyError(LLMSummarizationError):
    """Raised when API key is not available."""

    pass


class APIError(LLMSummarizationError):
    """Raised when API call fails after all retries."""

    pass


# =============================================================================
# Configuration
# =============================================================================

DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30


# =============================================================================
# Core Functions
# =============================================================================


def get_client(api_key: Optional[str] = None) -> OpenAI:
    """Create OpenAI client with API key from environment.

    Args:
        api_key: Optional API key override.

    Returns:
        Configured OpenAI client.

    Raises:
        APIKeyError: If API key is not provided or found in environment.
    """
    if api_key is None:
        api_key = os.environ.get("OPENAI_API_KEY")

    if not api_key:
        raise APIKeyError(
            "OPENAI_API_KEY environment variable is not set. "
            "Please set it with your OpenAI API key."
        )

    return OpenAI(api_key=api_key)


def summarize_text(
    text: str,
    model: str = DEFAULT_MODEL,
    max_retries: int = DEFAULT_MAX_RETRIES,
    api_key: Optional[str] = None,
) -> str:
    """Summarize text using OpenAI API.

    Args:
        text: Input text to summarize.
        model: OpenAI model to use (default: gpt-4o-mini).
        max_retries: Maximum number of retry attempts (default: 3).
        api_key: Optional API key override.

    Returns:
        Summarized text.

    Raises:
        APIKeyError: If API key is not available.
        APIError: If API call fails after all retries.
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    client = get_client(api_key)

    last_error: Optional[Exception] = None

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that summarizes text.",
                    },
                    {
                        "role": "user",
                        "content": f"Please summarize the following text:\n\n{text}",
                    },
                ],
                temperature=0.5,
                max_tokens=500,
            )

            return response.choices[0].message.content

        except Exception as e:
            last_error = e

            if attempt < max_retries - 1:
                # Exponential backoff: 1s, 2s, 4s, etc.
                wait_time = 2**attempt
                time.sleep(wait_time)
                continue
            else:
                break

    raise APIError(
        f"Failed to summarize text after {max_retries} attempts: {last_error}"
    )
