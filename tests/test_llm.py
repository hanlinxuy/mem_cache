"""Tests for LLM summarization module.

Tests verify:
- summarize_text() accepts text and returns string
- Retry logic works on failure
- API key is read from environment variable
"""

import os
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture(autouse=True)
def setup_env():
    """Set up test environment with API key."""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key-123"}, clear=False):
        yield


class TestSummarizeText:
    """Test cases for summarize_text function."""

    def test_summarize_text_accepts_text_and_returns_string(self):
        """Verify summarize_text accepts text input and returns a string."""
        from screenmem.llm import summarize_text

        # Mock the OpenAI client to avoid actual API call
        with patch("screenmem.llm.OpenAI") as mock_openai:
            mock_client = MagicMock()
            mock_response = MagicMock()
            mock_response.choices[0].message.content = "This is a summary."
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            result = summarize_text("This is some text to summarize.")

            assert isinstance(result, str)
            assert len(result) > 0

    def test_summarize_text_uses_gpt4o_mini_by_default(self):
        """Verify default model is gpt-4o-mini."""
        from screenmem.llm import summarize_text

        with patch("screenmem.llm.OpenAI") as mock_openai:
            mock_client = MagicMock()
            mock_response = MagicMock()
            mock_response.choices[0].message.content = "Summary"
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            summarize_text("Test text")

            # Verify gpt-4o-mini is used
            call_kwargs = mock_client.chat.completions.create.call_args.kwargs
            assert call_kwargs["model"] == "gpt-4o-mini"

    def test_summarize_text_uses_custom_model_when_provided(self):
        """Verify custom model can be specified."""
        from screenmem.llm import summarize_text

        with patch("screenmem.llm.OpenAI") as mock_openai:
            mock_client = MagicMock()
            mock_response = MagicMock()
            mock_response.choices[0].message.content = "Summary"
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            summarize_text("Test text", model="gpt-4")

            call_kwargs = mock_client.chat.completions.create.call_args.kwargs
            assert call_kwargs["model"] == "gpt-4"


class TestRetryLogic:
    """Test cases for retry logic on API failures."""

    def test_retry_on_api_failure(self):
        """Verify retry logic works on API failure."""
        from screenmem.llm import summarize_text

        with patch("screenmem.llm.OpenAI") as mock_openai:
            mock_client = MagicMock()
            mock_openai.return_value = mock_client

            # First two calls fail, third succeeds
            mock_client.chat.completions.create.side_effect = [
                Exception("API Error 1"),
                Exception("API Error 2"),
                MagicMock(choices=[MagicMock(message=MagicMock(content="Success"))]),
            ]

            result = summarize_text("Test text", max_retries=3)

            assert result == "Success"
            assert mock_client.chat.completions.create.call_count == 3

    def test_raise_after_max_retries_exceeded(self):
        """Verify exception is raised after max retries exceeded."""
        from screenmem.llm import summarize_text

        with patch("screenmem.llm.OpenAI") as mock_openai:
            mock_client = MagicMock()
            mock_openai.return_value = mock_client

            # All calls fail
            mock_client.chat.completions.create.side_effect = Exception("API Error")

            with pytest.raises(Exception, match="API Error"):
                summarize_text("Test text", max_retries=3)

            assert mock_client.chat.completions.create.call_count == 3


class TestAPIKey:
    """Test cases for API key handling."""

    def test_reads_api_key_from_environment_variable(self):
        """Verify API key is read from OPENAI_API_KEY env var."""
        from screenmem.llm import summarize_text

        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key-123"}):
            with patch("screenmem.llm.OpenAI") as mock_openai:
                mock_client = MagicMock()
                mock_response = MagicMock()
                mock_response.choices[0].message.content = "Summary"
                mock_client.chat.completions.create.return_value = mock_response
                mock_openai.return_value = mock_client

                summarize_text("Test text")

                mock_openai.assert_called_once_with(api_key="test-key-123")

    def test_raises_error_when_api_key_missing(self):
        """Verify error is raised when API key env var is not set."""
        from screenmem.llm import APIKeyError, summarize_text

        env_without_key = os.environ.copy()
        env_without_key.pop("OPENAI_API_KEY", None)

        with patch.dict(os.environ, env_without_key, clear=True):
            with pytest.raises(APIKeyError, match="OPENAI_API_KEY"):
                summarize_text("Test text")
