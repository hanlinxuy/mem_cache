"""Markdown summary and user profile module.

Provides functions for generating hourly markdown summaries
and maintaining a persistent user profile in markdown format.
"""

from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# =============================================================================
# Generate Summary
# =============================================================================


def generate_summary(
    summary_date: date,
    hour: int,
    contents: Dict[str, Any],
    base_dir: Optional[Path] = None,
) -> Path:
    """Generate markdown file for hourly summary.

    Creates a markdown file with the summary content, OCR texts,
    and metadata for a specific hour.

    Args:
        summary_date: Date for the summary.
        hour: Hour of the day (0-23).
        contents: Dictionary containing:
            - summary: Main summary text
            - ocr_texts: List of OCR extracted texts
            - app: Application name or None
            - url: URL if browsing or None
        base_dir: Base directory for storage. Defaults to project root.

    Returns:
        Path to the created markdown file.
    """
    if base_dir is None:
        base_dir = Path.cwd()

    # Create summaries directory structure: summaries/YYYY-MM-DD/
    date_str = summary_date.isoformat()
    summaries_dir = base_dir / "summaries" / date_str
    summaries_dir.mkdir(parents=True, exist_ok=True)

    # Generate filename: HH-00.md
    filename = f"{hour:02d}-00.md"
    file_path = summaries_dir / filename

    # Build markdown content
    md_content = _build_hourly_markdown(summary_date, hour, contents)

    # Write to file
    file_path.write_text(md_content)

    return file_path


def _build_hourly_markdown(
    summary_date: date, hour: int, contents: Dict[str, Any]
) -> str:
    """Build markdown content for hourly summary.

    Args:
        summary_date: Date of the summary.
        hour: Hour of the day.
        contents: Dictionary with summary content.

    Returns:
        Markdown formatted string.
    """
    lines = [
        f"# Hourly Summary - {summary_date.isoformat()}",
        "",
        f"## Time: {hour:02d}:00 - {hour + 1:02d}:00",
        "",
        "## Summary",
        "",
        contents.get("summary", "No summary available."),
        "",
    ]

    # Add OCR texts if available
    ocr_texts = contents.get("ocr_texts", [])
    if ocr_texts:
        lines.append("## OCR Texts")
        lines.append("")
        for text in ocr_texts:
            lines.append(f"```\n{text}\n```")
            lines.append("")

    # Add application info if available
    app = contents.get("app")
    url = contents.get("url")
    if app or url:
        lines.append("## Application")
        lines.append("")
        if app:
            lines.append(f"- **App**: {app}")
        if url:
            lines.append(f"- **URL**: {url}")
        lines.append("")

    return "\n".join(lines)


# =============================================================================
# Update User Profile
# =============================================================================


def update_user_profile(
    analysis_data: Dict[str, Any],
    base_dir: Optional[Path] = None,
) -> Path:
    """Update persistent markdown user profile.

    Creates or updates a markdown file containing user profile
    information derived from screenshot analysis.

    Args:
        analysis_data: Dictionary containing:
            - active_hours: Dict mapping hour strings to activity count
            - content_categories: Dict mapping category to percentage
            - common_apps: Dict mapping app name to usage count
            - focus_metrics: Dict with focus-related metrics
            - interest_tags: List of interest tags from OCR
        base_dir: Base directory for storage. Defaults to project root.

    Returns:
        Path to the user profile markdown file.
    """
    if base_dir is None:
        base_dir = Path.cwd()

    # Create user_profile directory
    user_profile_dir = base_dir / "user_profile"
    user_profile_dir.mkdir(parents=True, exist_ok=True)

    # Profile file path
    profile_path = user_profile_dir / "profile.md"

    # Build markdown content
    md_content = _build_profile_markdown(analysis_data)

    # Write to file
    profile_path.write_text(md_content)

    return profile_path


def _build_profile_markdown(analysis_data: Dict[str, Any]) -> str:
    """Build markdown content for user profile.

    Args:
        analysis_data: Dictionary with profile data.

    Returns:
        Markdown formatted string.
    """
    lines = [
        "# User Profile",
        "",
        f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]

    # Active Hours
    active_hours = analysis_data.get("active_hours", {})
    if active_hours:
        lines.extend(
            [
                "## Active Hours",
                "",
                "| Hour | Activity Count |",
                "|------|----------------|",
            ]
        )
        # Sort by hour
        for hour in sorted(active_hours.keys()):
            count = active_hours[hour]
            lines.append(f"| {hour} | {count} |")
        lines.append("")

    # Content Categories
    content_categories = analysis_data.get("content_categories", {})
    if content_categories:
        lines.extend(
            [
                "## Content Categories",
                "",
                "| Category | Percentage |",
                "|----------|------------|",
            ]
        )
        for category, percentage in sorted(content_categories.items()):
            lines.append(f"| {category} | {percentage}% |")
        lines.append("")

    # Common Apps
    common_apps = analysis_data.get("common_apps", {})
    if common_apps:
        lines.extend(
            [
                "## Common Apps",
                "",
                "| App | Usage Count |",
                "|-----|-------------|",
            ]
        )
        # Sort by count descending
        for app, count in sorted(common_apps.items(), key=lambda x: -x[1]):
            lines.append(f"| {app} | {count} |")
        lines.append("")

    # Focus Metrics
    focus_metrics = analysis_data.get("focus_metrics", {})
    if focus_metrics:
        lines.extend(
            [
                "## Focus Metrics",
                "",
            ]
        )
        avg_changes = focus_metrics.get("avg_screen_changes_per_hour", 0)
        total_screenshots = focus_metrics.get("total_screenshots", 0)
        lines.append(f"- Average screen changes per hour: {avg_changes}")
        lines.append(f"- Total screenshots: {total_screenshots}")
        lines.append("")

    # Interest Tags
    interest_tags = analysis_data.get("interest_tags", [])
    if interest_tags:
        lines.extend(
            [
                "## Interest Tags",
                "",
            ]
        )
        for tag in interest_tags:
            lines.append(f"- {tag}")
        lines.append("")

    return "\n".join(lines)
