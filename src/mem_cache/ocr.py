"""OCR module using pytesseract."""

import logging
from typing import Optional

import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)


class TesseractNotFoundError(Exception):
    """Raised when Tesseract is not installed or not in PATH."""

    pass


def extract_text(image: Image.Image, lang: str = "eng") -> str:
    """Extract text from a PIL Image using Tesseract OCR.

    Args:
        image: PIL Image object to extract text from.
        lang: Language configuration for Tesseract.
              Use 'eng' for English, 'chi_sim+eng' for Chinese + English.

    Returns:
        Extracted text as string.

    Raises:
        TesseractNotFoundError: If Tesseract is not installed or not in PATH.
    """
    if not isinstance(image, Image.Image):
        raise TypeError(f"Expected PIL Image, got {type(image)}")

    # Validate language parameter
    valid_langs = ["eng", "chi_sim", "chi_sim+eng", "chi_tra", "chi_tra+eng"]
    if lang not in valid_langs:
        logger.warning(f"Unknown language '{lang}', falling back to 'eng'")
        lang = "eng"

    try:
        # Extract text using pytesseract
        text = pytesseract.image_to_string(image, lang=lang)
        return text.strip()
    except pytesseract.TesseractNotFoundError as e:
        logger.error("Tesseract is not installed or not in PATH")
        raise TesseractNotFoundError(
            "Tesseract is not installed. Please install Tesseract OCR:\n"
            "  macOS: brew install tesseract\n"
            "  Ubuntu: sudo apt-get install tesseract-ocr\n"
            "  Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki"
        ) from e
    except Exception as e:
        logger.error(f"OCR extraction failed: {e}")
        raise
