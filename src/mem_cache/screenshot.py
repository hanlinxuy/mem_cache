"""Screenshot capture module using mss library.

Provides fast screenshot capture functionality with monitor selection
support. Uses mss for performance-critical screen capture.
"""

import mss
import mss.tools
from pathlib import Path
from typing import Optional, Union

from PIL import Image

from screenmem.config import ScreenshotConfig, StorageConfig, load_config


# =============================================================================
# Screenshot Capture
# =============================================================================


def screenshot_capture(monitor: int = 0) -> Image.Image:
    """Capture a screenshot using mss library.

    Args:
        monitor: Monitor number to capture.
                 0 = all monitors, 1 = primary, 2+ = additional monitors.

    Returns:
        PIL Image of the captured screenshot.

    Example:
        >>> img = screenshot_capture(monitor=1)
        >>> img.size
        (1920, 1080)
    """
    config = load_config()

    with mss.mss() as sct:
        # Determine which monitor to capture
        if monitor == 0:
            # Capture all monitors
            monitor_dict = sct.monitors[0]
        else:
            # Capture specific monitor (1 = primary, 2+ = secondary)
            # mss monitors list: index 0 = all, 1 = primary, 2 = secondary, etc.
            monitor_idx = min(monitor, len(sct.monitors) - 1)
            monitor_dict = sct.monitors[monitor_idx]

        # Grab the screenshot
        screenshot = sct.grab(monitor_dict)

        # Convert to PIL Image
        # mss returns BGRA pixels, need to convert to RGB
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")

    return img


# =============================================================================
# Save Screenshot
# =============================================================================


def save_screenshot(
    image: Image.Image,
    filepath: Union[str, Path],
    format: Optional[str] = None,
) -> Path:
    """Save a screenshot image to file.

    Args:
        image: PIL Image to save.
        filepath: Destination file path.
        format: Image format (png, jpeg, etc.). If None, inferred from extension.

    Returns:
        Path to the saved file.

    Example:
        >>> img = screenshot_capture(monitor=1)
        >>> save_screenshot(img, "data/screenshots/screenshot.png")
        PosixPath('data/screenshots/screenshot.png')
    """
    filepath = Path(filepath)

    # Create directory if it doesn't exist
    filepath.parent.mkdir(parents=True, exist_ok=True)

    # Determine format from extension if not provided
    if format is None:
        format = filepath.suffix.lstrip(".").lower()
        if not format:
            format = "png"

    # Save the image
    image.save(filepath, format=format.upper())

    return filepath


# =============================================================================
# Utility Functions
# =============================================================================


def get_default_screenshot_dir() -> Path:
    """Get the default screenshot directory from config.

    Returns:
        Path to the screenshots directory.
    """
    config = load_config()
    return Path(config.storage.screenshots_dir)
