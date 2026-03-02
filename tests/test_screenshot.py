"""Tests for screenshot module."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image


class TestScreenshotCapture:
    """Tests for screenshot_capture function."""

    @patch("screenmem.screenshot.mss")
    def test_returns_pil_image(self, mock_mss):
        """Verify screenshot_capture returns a PIL Image."""
        # Mock mss
        mock_sct = MagicMock()
        mock_img = MagicMock()
        mock_img.size = (1920, 1080)
        mock_img.bgra = b"\x00" * (1920 * 1080 * 4)
        mock_sct.grab.return_value = mock_img
        mock_mss.return_value.__enter__.return_value = mock_sct

        from screenmem.screenshot import screenshot_capture

        image = screenshot_capture(monitor=1)
        assert isinstance(image, Image.Image)

    @patch("screenmem.screenshot.mss")
    def test_captures_with_monitor_zero(self, mock_mss):
        """Verify monitor=0 captures all monitors."""
        mock_sct = MagicMock()
        mock_img = MagicMock()
        mock_img.size = (3840, 1080)
        mock_img.bgra = b"\x00" * (3840 * 1080 * 4)
        mock_sct.grab.return_value = mock_img
        mock_mss.return_value.__enter__.return_value = mock_sct

        from screenmem.screenshot import screenshot_capture

        image = screenshot_capture(monitor=0)
        assert isinstance(image, Image.Image)
        assert image.size[0] > 0
        assert image.size[1] > 0

    @patch("screenmem.screenshot.mss")
    def test_captures_with_monitor_one(self, mock_mss):
        """Verify monitor=1 captures primary monitor."""
        mock_sct = MagicMock()
        mock_img = MagicMock()
        mock_img.size = (1920, 1080)
        mock_img.bgra = b"\x00" * (1920 * 1080 * 4)
        mock_sct.grab.return_value = mock_img
        mock_mss.return_value.__enter__.return_value = mock_sct

        from screenmem.screenshot import screenshot_capture

        image = screenshot_capture(monitor=1)
        assert isinstance(image, Image.Image)

    @patch("screenmem.screenshot.mss")
    def test_image_has_valid_dimensions(self, mock_mss):
        """Verify captured image has valid dimensions."""
        mock_sct = MagicMock()
        mock_img = MagicMock()
        mock_img.size = (1920, 1080)
        mock_img.bgra = b"\x00" * (1920 * 1080 * 4)
        mock_sct.grab.return_value = mock_img
        mock_mss.return_value.__enter__.return_value = mock_sct

        from screenmem.screenshot import screenshot_capture

        image = screenshot_capture(monitor=1)
        width, height = image.size
        assert width > 0
        assert height > 0


class TestSaveScreenshot:
    """Tests for save_screenshot function."""

    def test_saves_to_file(self, tmp_path):
        """Verify screenshot can be saved to file."""
        from screenmem.screenshot import save_screenshot

        # Create a simple test image
        image = Image.new("RGB", (100, 100), color="red")
        filepath = tmp_path / "test_screenshot.png"

        result = save_screenshot(image, str(filepath))

        assert filepath.exists()
        assert result == filepath

    def test_creates_directory_if_not_exists(self, tmp_path):
        """Verify directory is created if it doesn't exist."""
        from screenmem.screenshot import save_screenshot

        image = Image.new("RGB", (100, 100), color="red")
        new_dir = tmp_path / "new_subdir"
        filepath = new_dir / "test.png"

        result = save_screenshot(image, str(filepath))

        assert new_dir.exists()
        assert filepath.exists()

    def test_returns_filepath(self, tmp_path):
        """Verify save_screenshot returns the filepath."""
        from screenmem.screenshot import save_screenshot

        image = Image.new("RGB", (100, 100), color="red")
        filepath = tmp_path / "return_test.png"

        result = save_screenshot(image, str(filepath))

        assert isinstance(result, (str, Path))


class TestMonitorSelection:
    """Tests for monitor selection functionality."""

    @patch("screenmem.screenshot.mss")
    def test_monitor_zero_captures_all(self, mock_mss):
        """Verify monitor=0 captures all monitors."""
        mock_sct = MagicMock()
        mock_img = MagicMock()
        mock_img.size = (3840, 1080)
        mock_img.bgra = b"\x00" * (3840 * 1080 * 4)
        mock_sct.grab.return_value = mock_img
        mock_mss.return_value.__enter__.return_value = mock_sct

        from screenmem.screenshot import screenshot_capture

        image = screenshot_capture(monitor=0)
        assert isinstance(image, Image.Image)
        assert image.size[0] > 0
        assert image.size[1] > 0

    @patch("screenmem.screenshot.mss")
    def test_monitor_one_captures_primary(self, mock_mss):
        """Verify monitor=1 captures primary monitor."""
        mock_sct = MagicMock()
        mock_img = MagicMock()
        mock_img.size = (1920, 1080)
        mock_img.bgra = b"\x00" * (1920 * 1080 * 4)
        mock_sct.grab.return_value = mock_img
        mock_mss.return_value.__enter__.return_value = mock_sct

        from screenmem.screenshot import screenshot_capture

        image = screenshot_capture(monitor=1)
        assert isinstance(image, Image.Image)
        assert image.size[0] > 0
        assert image.size[1] > 0
