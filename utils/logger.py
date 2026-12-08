"""Structured logging configuration for TestPilot AI."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from utils.config import get_config

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
_CONFIGURED = False


def setup_logging(
    log_file: Optional[Path] = None,
    level: int = logging.INFO,
) -> Path:
    """Configure root logging with rotating file and stream handlers."""
    global _CONFIGURED
    cfg = get_config()
    target_log = log_file or (cfg.logs_dir / "testpilot.log")
    target_log.parent.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger("testpilot")
    if _CONFIGURED and root_logger.handlers:
        return target_log

    root_logger.setLevel(level)
    formatter = logging.Formatter(fmt=_LOG_FORMAT, datefmt=_DATE_FORMAT)

    file_handler = RotatingFileHandler(
        filename=str(target_log),
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    root_logger.handlers.clear()
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    root_logger.propagate = False

    _CONFIGURED = True
    return target_log


def get_logger(name: str) -> logging.Logger:
    """Return a namespaced TestPilot AI logger."""
    setup_logging()
    normalized = name if name.startswith("testpilot.") else f"testpilot.{name}"
    return logging.getLogger(normalized)
