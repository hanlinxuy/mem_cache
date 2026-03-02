"""CLI entry point for screenmem.

This module provides the command-line interface for the screenshot RAG system.
Supports running as: python -m screenmem
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from screenmem import __version__
from screenmem.scheduler import Scheduler


# =============================================================================
# CLI Argument Parsing
# =============================================================================


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the CLI.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="screenmem",
        description="Screenshot-based RAG memory system with OCR and LLM summarization.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m screenmem --help           Show this help message
  python -m screenmem --version        Show version information
  python -m screenmem start            Start capturing screenshots
  python -m screenmem start --interval 30  Capture every 30 seconds
        """,
    )

    # Version flag
    parser.add_argument(
        "--version",
        action="version",
        version=f"screenmem {__version__}",
        help="Show version information and exit",
    )

    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Start command
    start_parser = subparsers.add_parser(
        "start",
        help="Start the screenshot capture scheduler",
        description="Begin capturing screenshots at regular intervals",
    )
    start_parser.add_argument(
        "--interval",
        type=int,
        choices=[30, 60],
        default=None,
        help="Capture interval in seconds (30 or 60). Default: from config (60)",
    )
    start_parser.add_argument(
        "--monitor",
        type=int,
        default=0,
        help="Monitor to capture (0=all, 1=primary, etc.). Default: 0",
    )
    start_parser.add_argument(
        "--no-summaries",
        action="store_true",
        help="Disable hourly LLM summaries",
    )
    start_parser.add_argument(
        "--no-cleanup",
        action="store_true",
        help="Disable 7-day automatic cleanup",
    )

    return parser


# =============================================================================
# Main Entry Point
# =============================================================================


def main(args: Optional[list] = None) -> int:
    """Main entry point for the CLI.

    Args:
        args: Command-line arguments. If None, uses sys.argv.

    Returns:
        Exit code (0 for success, non-zero for failure).
    """
    parser = create_parser()
    parsed_args = parser.parse_args(args)

    # Handle no command (show help)
    if parsed_args.command is None:
        parser.print_help()
        return 0

    # Handle start command
    if parsed_args.command == "start":
        try:
            scheduler = Scheduler(
                interval_seconds=parsed_args.interval,
                monitor=parsed_args.monitor,
                enable_summaries=not parsed_args.no_summaries,
                enable_cleanup=not parsed_args.no_cleanup,
            )
            scheduler.run()
            return 0
        except KeyboardInterrupt:
            print("\nShutdown requested. Exiting...")
            return 0
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
