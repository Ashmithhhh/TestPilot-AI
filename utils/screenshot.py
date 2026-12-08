"""Screenshot capture utilities for failure and evidence collection."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from selenium.common.exceptions import WebDriverException
from selenium.webdriver.remote.webdriver import WebDriver

from utils.config import get_config
from utils.logger import get_logger

logger = get_logger("screenshot")


def _sanitize_token(value: str) -> str:
    """Sanitize identifiers for cross-platform safe filenames."""
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value.strip())
    return cleaned.strip("_")[:60] or "unknown"


def capture_screenshot(
    driver: WebDriver,
    test_id: str,
    bug_id: Optional[str] = None,
    output_dir: Optional[Path] = None,
) -> Optional[str]:
    """Capture a PNG screenshot from the active WebDriver session.

    Returns the POSIX-normalized path string on success, or None if capture fails.
    """
    cfg = get_config()
    target_dir = output_dir or cfg.screenshots_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    safe_test = _sanitize_token(test_id)
    safe_bug = _sanitize_token(bug_id) if bug_id else "evidence"
    filename = f"{safe_test}_{safe_bug}_{timestamp}.png"
    filepath = target_dir / filename

    try:
        saved = driver.save_screenshot(str(filepath))
        if saved and filepath.exists():
            logger.info("Captured failure screenshot: %s", filepath.as_posix())
            return filepath.as_posix()
        logger.warning("WebDriver reported screenshot failure for %s", test_id)
        return None
    except WebDriverException as exc:
        logger.error("Could not capture screenshot for %s: %s", test_id, exc)
        return None
