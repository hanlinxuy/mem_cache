"""Tests for OCR module."""

import shutil

import pytest
from PIL import Image

# Check if Tesseract is available (both library and binary)
tesseract_available = shutil.which("tesseract") is not None

from screenmem.ocr import TesseractNotFoundError, extract_text


class TestExtractText:
    """Tests for extract_text function."""

    @pytest.mark.skipif(not tesseract_available, reason="Tesseract not installed")
    def test_accepts_pil_image(self):
        """Verify extract_text accepts PIL Image and returns string."""
        # Create a simple test image
        image = Image.new("RGB", (100, 100), color="white")

        result = extract_text(image)

        assert isinstance(result, str)

    @pytest.mark.skipif(not tesseract_available, reason="Tesseract not installed")
    def test_returns_string_type(self):
        """Verify return type is string."""
        image = Image.new("RGB", (50, 50), color="white")

        result = extract_text(image)

        assert type(result) == str

    @pytest.mark.skipif(not tesseract_available, reason="Tesseract not installed")
    def test_language_configuration_english(self):
        """Verify English language configuration works."""
        image = Image.new("RGB", (100, 100), color="white")

        result = extract_text(image, lang="eng")

        assert isinstance(result, str)

    @pytest.mark.skipif(not tesseract_available, reason="Tesseract not installed")
    def test_language_configuration_chinese_english(self):
        """Verify Chinese + English language configuration works."""
        image = Image.new("RGB", (100, 100), color="white")

        result = extract_text(image, lang="chi_sim+eng")

        assert isinstance(result, str)

    @pytest.mark.skipif(not tesseract_available, reason="Tesseract not installed")
    def test_returns_empty_string_for_empty_image(self):
        """Verify returns empty string for blank white image."""
        image = Image.new("RGB", (100, 100), color="white")

        result = extract_text(image)

        # Blank image should return empty or near-empty string
        assert isinstance(result, str)
        assert len(result) < 10  # Should be empty or very short

    @pytest.mark.skipif(not tesseract_available, reason="Tesseract not installed")
    def test_handles_different_image_sizes(self):
        """Verify function works with different image dimensions."""
        for size in [(50, 50), (200, 100), (100, 200)]:
            image = Image.new("RGB", size, color="white")
            result = extract_text(image)
            assert isinstance(result, str)


class TestTesseractNotFoundError:
    """Tests for TesseractNotFoundError exception."""

    def test_raises_tesseract_not_found_error(self):
        """Verify TesseractNotFoundError is raised when Tesseract not installed."""
        if tesseract_available:
            pytest.skip("Tesseract is installed, cannot test this error")

        image = Image.new("RGB", (100, 100), color="white")

        with pytest.raises(TesseractNotFoundError):
            extract_text(image)

    def test_tesseract_not_found_error_is_exception(self):
        """Verify TesseractNotFoundError is a proper exception."""
        assert issubclass(TesseractNotFoundError, Exception)

    def test_invalid_image_type_raises_type_error(self):
        """Verify TypeError is raised for non-PIL Image input."""
        if not tesseract_available:
            pytest.skip("Tesseract not installed")

        with pytest.raises(TypeError):
            extract_text("not an image")

    def test_invalid_language_falls_back_to_english(self):
        """Verify invalid language falls back to English."""
        if not tesseract_available:
            pytest.skip("Tesseract not installed")

        image = Image.new("RGB", (100, 100), color="white")
        # Should not raise, just fall back to eng
        result = extract_text(image, lang="invalid_lang")
        assert isinstance(result, str)
