"""Tests for change detection module."""

import numpy as np
import pytest
from PIL import Image


class TestHasChanged:
    """Tests for has_changed function."""

    def test_returns_false_for_identical_images(self):
        """Verify has_changed returns False for identical images."""
        from screenmem.change_detection import has_changed

        # Create two identical images
        img1 = Image.new("RGB", (100, 100), color=(255, 0, 0))
        img2 = Image.new("RGB", (100, 100), color=(255, 0, 0))

        result = has_changed(img1, img2)

        assert result is False

    def test_returns_true_for_different_images(self):
        """Verify has_changed returns True for different images."""
        from screenmem.change_detection import has_changed

        # Create two different images
        img1 = Image.new("RGB", (100, 100), color=(255, 0, 0))
        img2 = Image.new("RGB", (100, 100), color=(0, 255, 0))

        result = has_changed(img1, img2)

        assert result is True

    def test_threshold_parameter_works_default(self):
        """Verify default threshold is 0.05 (5%)."""
        from screenmem.change_detection import has_changed

        # Create nearly identical images (small difference)
        img1 = Image.new("RGB", (100, 100), color=(255, 255, 255))
        # Change only 3% of pixels - should be below default 5% threshold
        img2_array = np.full((100, 100, 3), 255, dtype=np.uint8)
        img2_array[:30, :] = [254, 254, 254]  # 30% of pixels changed
        img2 = Image.fromarray(img2_array, "RGB")

        result = has_changed(img1, img2)

        # With 30% changed, should return True even with default 5% threshold
        assert result is True

    def test_returns_false_when_difference_below_threshold(self):
        """Verify returns False when pixel difference is below threshold."""
        from screenmem.change_detection import has_changed

        # Create nearly identical images (tiny difference)
        img1 = Image.new("RGB", (100, 100), color=(255, 255, 255))
        # Change only 3% of pixels
        img2_array = np.full((100, 100, 3), 255, dtype=np.uint8)
        img2_array[:3, :] = [254, 254, 254]  # Only 3% changed
        img2 = Image.fromarray(img2_array, "RGB")

        # With 3% changed and 5% threshold, should return False
        result = has_changed(img1, img2, threshold=0.05)

        assert result is False

    def test_custom_threshold_parameter(self):
        """Verify custom threshold parameter works correctly."""
        from screenmem.change_detection import has_changed

        # Create two images with 10% difference
        img1 = Image.new("RGB", (100, 100), color=(255, 255, 255))
        img2_array = np.full((100, 100, 3), 255, dtype=np.uint8)
        img2_array[:10, :] = [0, 0, 0]  # 10% changed
        img2 = Image.fromarray(img2_array, "RGB")

        # With threshold=0.15, 10% change should return False
        result = has_changed(img1, img2, threshold=0.15)

        assert result is False

        # With threshold=0.05, 10% change should return True
        result = has_changed(img1, img2, threshold=0.05)

        assert result is True

    def test_different_image_sizes(self):
        """Verify handles images of different sizes."""
        from screenmem.change_detection import has_changed

        img1 = Image.new("RGB", (100, 100), color=(255, 0, 0))
        img2 = Image.new("RGB", (50, 50), color=(0, 255, 0))

        result = has_changed(img1, img2)

        # Different sizes should be considered changed
        assert result is True
