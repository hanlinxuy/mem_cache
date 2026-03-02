"""Main scheduler module for screenmem.

This module orchestrates the screenshot capture workflow:
- Screenshot capture at regular intervals
- Change detection before OCR
- OCR text extraction
- Vector storage with embeddings
- Hourly summary generation
- User profile updates
- 7-day cleanup
- Single instance lock
- Graceful shutdown handling
"""

import fcntl
import logging
import os
import signal
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image

from screenmem import __version__
from screenmem.change_detection import has_changed
from screenmem.cleanup import cleanup_old_files
from screenmem.config import Config, load_config
from screenmem.llm import APIKeyError, summarize_text
from screenmem.markdown import generate_summary, update_user_profile
from screenmem.ocr import TesseractNotFoundError, extract_text
from screenmem.screenshot import save_screenshot, screenshot_capture
from screenmem.vector_store import VectorStore


# =============================================================================
# Logging Configuration
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# =============================================================================
# Lock File Management
# =============================================================================

LOCK_FILE = Path("/tmp/screenmem.lock")


class SingleInstanceLock:
    """Context manager for single instance lock."""

    def __init__(self, lock_path: Path = LOCK_FILE):
        self.lock_path = lock_path
        self.lock_file: Optional[Any] = None

    def __enter__(self) -> "SingleInstanceLock":
        """Acquire the lock."""
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock_file = open(self.lock_path, "w")
        try:
            fcntl.flock(self.lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.lock_file.write(str(os.getpid()))
            self.lock_file.flush()
            return self
        except (IOError, OSError):
            self.lock_file.close()
            raise RuntimeError(
                f"Another instance of screenmem is already running. "
                f"Remove {self.lock_path} if you're sure no other instance is running."
            )

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Release the lock."""
        if self.lock_file:
            try:
                fcntl.flock(self.lock_file.fileno(), fcntl.LOCK_UN)
                self.lock_file.close()
            except Exception:
                pass
            try:
                self.lock_path.unlink(missing_ok=True)
            except Exception:
                pass


# =============================================================================
# Scheduler Class
# =============================================================================


class Scheduler:
    """Main scheduler for screenshot capture and processing.

    This class orchestrates the entire workflow of capturing screenshots,
    performing OCR, storing in vector database, and generating summaries.
    """

    def __init__(
        self,
        interval_seconds: Optional[int] = None,
        monitor: int = 0,
        enable_summaries: bool = True,
        enable_cleanup: bool = True,
        config_path: Optional[Path] = None,
    ):
        """Initialize the scheduler.

        Args:
            interval_seconds: Capture interval in seconds. If None, uses config.
            monitor: Monitor number to capture (0 = all).
            enable_summaries: Enable hourly LLM summaries.
            enable_cleanup: Enable 7-day automatic cleanup.
            config_path: Optional path to config file.
        """
        # Load configuration
        self.config = load_config() if config_path is None else load_config(config_path)

        # Override interval if provided
        self.interval_seconds = (
            interval_seconds or self.config.screenshot.interval_seconds
        )
        self.monitor = monitor
        self.enable_summaries = enable_summaries
        self.enable_cleanup = enable_cleanup

        # State tracking
        self.last_screenshot: Optional[Image.Image] = None
        self.last_screenshot_path: Optional[Path] = None
        self.screenshot_count = 0
        self.hourly_screenshot_count = 0
        self.hourly_ocr_texts: List[str] = []
        self.last_hour = datetime.now().hour

        # Initialize components
        self.vector_store: Optional[VectorStore] = None
        self._shutdown_requested = False

        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum: int, frame: Any) -> None:
        """Handle shutdown signals gracefully."""
        logger.info("Shutdown signal received, finishing current task...")
        self._shutdown_requested = True

    def _init_vector_store(self) -> None:
        """Initialize the vector store."""
        if self.vector_store is None:
            self.vector_store = VectorStore(
                persist_directory=self.config.storage.chroma_db_dir
            )
            logger.info("Vector store initialized")

    def _capture_and_process(self) -> None:
        """Capture screenshot and process it through the pipeline."""
        logger.debug("Capturing screenshot...")
        screenshot = screenshot_capture(monitor=self.monitor)
        self.screenshot_count += 1

        # Check for changes if we have a previous screenshot
        should_process = True
        if self.last_screenshot is not None:
            changed = has_changed(self.last_screenshot, screenshot)
            if not changed:
                logger.debug("No change detected, skipping OCR")
                should_process = False

        # Save screenshot
        timestamp = datetime.now()
        screenshot_dir = Path(self.config.storage.screenshots_dir)
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        filename = f"screenshot_{timestamp.strftime('%Y%m%d_%H%M%S')}.png"
        screenshot_path = screenshot_dir / filename

        save_screenshot(screenshot, screenshot_path)
        logger.info(f"Screenshot saved: {screenshot_path}")

        # Store for next comparison
        self.last_screenshot = screenshot
        self.last_screenshot_path = screenshot_path

        # Process if changed
        if should_process:
            self._process_screenshot(screenshot, timestamp, screenshot_path)
        else:
            logger.debug("Skipping OCR (no change)")

    def _process_screenshot(
        self,
        screenshot: Image.Image,
        timestamp: datetime,
        screenshot_path: Path,
    ) -> None:
        """Process a single screenshot with OCR and storage."""
        # Perform OCR
        text = self._perform_ocr(screenshot)
        if not text:
            logger.debug("No text extracted from screenshot")
            return

        # Save OCR text
        ocr_dir = Path(self.config.storage.ocr_texts_dir)
        ocr_dir.mkdir(parents=True, exist_ok=True)
        ocr_filename = f"ocr_{timestamp.strftime('%Y%m%d_%H%M%S')}.txt"
        ocr_path = ocr_dir / ocr_filename
        ocr_path.write_text(text)
        logger.info(f"OCR text saved: {ocr_path}")

        # Store in vector database
        self._store_in_vector_db(text, timestamp, screenshot_path)

        # Track for hourly summary
        self.hourly_ocr_texts.append(text)
        self.hourly_screenshot_count += 1

    def _perform_ocr(self, screenshot: Image.Image) -> str:
        """Perform OCR on screenshot.

        Args:
            screenshot: PIL Image to process.

        Returns:
            Extracted text or empty string on failure.
        """
        try:
            text = extract_text(screenshot, lang=self.config.ocr.language)
            return text
        except TesseractNotFoundError:
            logger.warning("Tesseract not found, skipping OCR")
            return ""
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return ""

    def _store_in_vector_db(
        self,
        text: str,
        timestamp: datetime,
        screenshot_path: Path,
    ) -> None:
        """Store OCR text in vector database with embedding.

        Args:
            text: OCR text to store.
            timestamp: Timestamp of the screenshot.
            screenshot_path: Path to the screenshot file.
        """
        self._init_vector_store()

        try:
            # Generate embedding
            embedding = self._generate_embedding(text)
            if embedding is None:
                logger.warning("Failed to generate embedding, skipping storage")
                return

            # Create document ID
            doc_id = f"doc_{timestamp.strftime('%Y%m%d_%H%M%S')}"

            # Add to vector store
            self.vector_store.add(
                documents=[text],
                embeddings=[embedding],
                ids=[doc_id],
            )
            logger.info(f"Stored in vector store: {doc_id}")

        except Exception as e:
            logger.error(f"Failed to store in vector DB: {e}")

    def _generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text using sentence-transformers.

        Args:
            text: Text to embed.

        Returns:
            Embedding vector or None on failure.
        """
        try:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(
                self.config.embedding.model,
                device=self.config.embedding.device,
            )
            embedding = model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except ImportError:
            logger.warning("sentence-transformers not available, skipping embedding")
            return None
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            return None

    def _generate_hourly_summary(self) -> None:
        """Generate hourly summary using LLM."""
        if not self.hourly_ocr_texts:
            logger.debug("No OCR texts for hourly summary")
            return

        if not self.enable_summaries:
            logger.debug("Summaries disabled, skipping")
            return

        # Check for API key
        import os

        api_key = os.environ.get(self.config.llm.api_key_env)
        if not api_key:
            logger.warning(
                f"{self.config.llm.api_key_env} not set, skipping LLM summary"
            )
            return

        try:
            # Combine OCR texts
            combined_text = "\n\n---\n\n".join(self.hourly_ocr_texts)

            # Summarize using LLM
            summary = summarize_text(
                combined_text,
                model=self.config.llm.model,
                api_key=api_key,
            )

            # Generate markdown summary
            now = datetime.now()
            summary_path = generate_summary(
                summary_date=now.date(),
                hour=now.hour,
                contents={
                    "summary": summary,
                    "ocr_texts": self.hourly_ocr_texts[:5],  # Limit to 5 texts
                },
                base_dir=Path.cwd(),
            )
            logger.info(f"Hourly summary saved: {summary_path}")

            # Update user profile
            self._update_user_profile()

        except APIKeyError:
            logger.warning("OpenAI API key not set, skipping LLM summary")
        except Exception as e:
            logger.error(f"Failed to generate hourly summary: {e}")

    def _update_user_profile(self) -> None:
        """Update the user profile with current analysis data."""
        try:
            # Build analysis data from recent captures
            analysis_data: Dict[str, Any] = {
                "active_hours": {
                    f"{datetime.now().hour:02d}": self.hourly_screenshot_count
                },
                "content_categories": {},  # Could be enhanced with classification
                "common_apps": {},  # Could be enhanced with app detection
                "focus_metrics": {
                    "avg_screen_changes_per_hour": self.hourly_screenshot_count,
                    "total_screenshots": self.screenshot_count,
                },
                "interest_tags": [],  # Could extract from OCR text
            }

            profile_path = update_user_profile(
                analysis_data=analysis_data,
                base_dir=Path.cwd(),
            )
            logger.info(f"User profile updated: {profile_path}")

        except Exception as e:
            logger.error(f"Failed to update user profile: {e}")

    def _run_cleanup(self) -> None:
        """Run cleanup of old files."""
        if not self.enable_cleanup:
            logger.debug("Cleanup disabled, skipping")
            return

        try:
            base_dir = Path.cwd() / "data"
            deleted = cleanup_old_files(base_dir, days=self.config.retention.days)
            logger.info(f"Cleanup completed: {len(deleted)} files deleted")
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")

    def _check_hourly_tasks(self) -> None:
        """Check if we need to run hourly tasks."""
        current_hour = datetime.now().hour
        if current_hour != self.last_hour:
            logger.info(f"Hour changed from {self.last_hour} to {current_hour}")
            # Generate summary for the previous hour
            self._generate_hourly_summary()
            # Reset hourly counters
            self.hourly_ocr_texts = []
            self.hourly_screenshot_count = 0
            self.last_hour = current_hour

    def _run_daily_tasks(self) -> None:
        """Run tasks that should happen daily (like cleanup)."""
        # Cleanup can be done daily
        if self.enable_cleanup:
            self._run_cleanup()

    def run(self) -> None:
        """Run the main scheduler loop."""
        logger.info(f"Starting screenmem scheduler v{__version__}")
        logger.info(f"Capture interval: {self.interval_seconds} seconds")
        logger.info(f"Monitor: {self.monitor}")
        logger.info(f"Summaries: {'enabled' if self.enable_summaries else 'disabled'}")
        logger.info(f"Cleanup: {'enabled' if self.enable_cleanup else 'disabled'}")

        # Track last cleanup time
        last_cleanup_time = datetime.now()

        try:
            while not self._shutdown_requested:
                try:
                    # Capture and process screenshot
                    self._capture_and_process()

                    # Check for hourly tasks
                    self._check_hourly_tasks()

                    # Run cleanup daily
                    if (datetime.now() - last_cleanup_time).hours >= 24:
                        self._run_cleanup()
                        last_cleanup_time = datetime.now()

                    # Sleep until next capture
                    # Using a loop with shorter sleep to respond to shutdown faster
                    for _ in range(self.interval_seconds):
                        if self._shutdown_requested:
                            break
                        time.sleep(1)

                except Exception as e:
                    logger.error(f"Error in capture loop: {e}")
                    # Continue on error
                    time.sleep(self.interval_seconds)

        finally:
            # Final hourly summary before exit
            if self.hourly_ocr_texts:
                logger.info("Generating final hourly summary...")
                self._generate_hourly_summary()

            logger.info("Scheduler stopped")


# =============================================================================
# Main Entry Point
# =============================================================================


def main() -> int:
    """Main entry point for the scheduler."""
    try:
        with SingleInstanceLock():
            scheduler = Scheduler()
            scheduler.run()
            return 0
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nShutdown requested. Exiting...")
        return 0


if __name__ == "__main__":
    sys.exit(main())
