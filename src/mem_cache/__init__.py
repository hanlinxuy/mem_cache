"""screenmem - Screenshot-based RAG memory system.

This package provides screenshot capture with OCR, LLM summarization,
vector storage, and user profile generation.
"""

__version__ = "0.1.0"

# Main exports
from screenmem.scheduler import Scheduler

__all__ = ["Scheduler", "__version__"]
