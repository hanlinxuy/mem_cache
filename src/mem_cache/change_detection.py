"""Change detection module for comparing PIL Images.

Provides pixel-based difference detection between images with
configurable threshold support.
"""

import numpy as np
from PIL import Image


def has_changed(
    image1: Image.Image, image2: Image.Image, threshold: float = 0.05
) -> bool:
    """Compare two PIL Images and detect if they have changed.

    Compares pixel differences between two images and returns True
    if the percentage of changed pixels exceeds the threshold.

    Args:
        image1: First PIL Image to compare.
        image2: Second PIL Image to compare.
        threshold: Percentage threshold (0.0 to 1.0) for considering
                   images as changed. Default is 0.05 (5%).

    Returns:
        True if the percentage of changed pixels exceeds threshold,
        False otherwise.

    Example:
        >>> from PIL import Image
        >>> img1 = Image.new("RGB", (100, 100), (255, 0, 0))
        >>> img2 = Image.new("RGB", (100, 100), (0, 255, 0))
        >>> has_changed(img1, img2)
        True
    """
    # Handle different sizes
    if image1.size != image2.size:
        return True

    # Convert images to numpy arrays for pixel comparison
    arr1 = np.array(image1.convert("RGB"))
    arr2 = np.array(image2.convert("RGB"))

    # Calculate pixel-wise difference
    # Use absolute difference and sum across RGB channels
    diff = np.abs(arr1.astype(np.int16) - arr2.astype(np.int16))
    # A pixel is "changed" if any channel differs
    changed_pixels = np.any(diff > 0, axis=2)

    # Calculate percentage of changed pixels
    total_pixels = changed_pixels.size
    changed_count = np.sum(changed_pixels)
    changed_percentage = changed_count / total_pixels

    # Return True if change exceeds threshold
    return bool(changed_percentage > threshold)
