"""Centralized configuration management for TestPilot AI."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

from dotenv import load_dotenv

BASE_DIR: Path = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _parse_bool(value: str | None, default: bool = False) -> bool:
    """Parse boolean environment variable values safely."""
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_int(value: str | None, default: int) -> int:
    """Parse integer environment variable values safely."""
    if value is None:
        return default
    try:
        return int(value.strip())
    except ValueError:
        return default


def _parse_csv(value: str | None, default: List[str]) -> List[str]:
    """Parse comma-separated values into a cleaned list."""
    if not value:
        return default
    items = [item.strip().lower() for item in value.split(",") if item.strip()]
    return items or default


@dataclass(frozen=True)
class BrowserConfig:
    """Browser and WebDriver runtime settings."""

    browser: str = field(
        default_factory=lambda: os.getenv("TESTPILOT_BROWSER", "chrome").strip().lower()
    )
    headless: bool = field(
        default_factory=lambda: _parse_bool(os.getenv("TESTPILOT_HEADLESS"), True)
    )
    explicit_timeout: int = field(
        default_factory=lambda: _parse_int(os.getenv("TESTPILOT_TIMEOUT"), 10)
    )
    page_load_timeout: int = field(
        default_factory=lambda: _parse_int(os.getenv("TESTPILOT_PAGE_LOAD_TIMEOUT"), 30)
    )
    window_width: int = field(
        default_factory=lambda: _parse_int(os.getenv("TESTPILOT_WINDOW_WIDTH"), 1920)
    )
    window_height: int = field(
        default_factory=lambda: _parse_int(os.getenv("TESTPILOT_WINDOW_HEIGHT"), 1080)
    )


@dataclass(frozen=True)
class CredentialsConfig:
    """Test credentials loaded from environment variables."""

    standard_user: str = field(
        default_factory=lambda: os.getenv("SAUCEDEMO_STANDARD_USER", "standard_user")
    )
    locked_user: str = field(
        default_factory=lambda: os.getenv("SAUCEDEMO_LOCKED_USER", "locked_out_user")
    )
    problem_user: str = field(
        default_factory=lambda: os.getenv("SAUCEDEMO_PROBLEM_USER", "problem_user")
    )
    password: str = field(
        default_factory=lambda: os.getenv("SAUCEDEMO_PASSWORD", "secret_sauce")
    )


@dataclass(frozen=True)
class LLMConfig:
    """Optional external LLM provider settings for AI failure analysis."""

    provider: str = field(
        default_factory=lambda: os.getenv("TESTPILOT_LLM_PROVIDER", "none").strip().lower()
    )
    api_key: str = field(
        default_factory=lambda: os.getenv("TESTPILOT_LLM_API_KEY", "").strip()
    )
    model: str = field(
        default_factory=lambda: os.getenv("TESTPILOT_LLM_MODEL", "").strip()
    )
    base_url: str = field(
        default_factory=lambda: os.getenv("TESTPILOT_LLM_BASE_URL", "").strip()
    )


@dataclass(frozen=True)
class AppConfig:
    """Top-level application paths, target settings, and sub-configurations."""

    base_dir: Path = BASE_DIR
    reports_dir: Path = BASE_DIR / "reports"
    screenshots_dir: Path = BASE_DIR / "screenshots"
    logs_dir: Path = BASE_DIR / "logs"
    data_dir: Path = BASE_DIR / "data"
    db_path: Path = BASE_DIR / "data" / "testpilot_history.db"
    base_url: str = field(
        default_factory=lambda: os.getenv(
            "TESTPILOT_BASE_URL", "https://www.saucedemo.com/"
        ).strip()
    )
    allowed_domains: List[str] = field(
        default_factory=lambda: _parse_csv(
            os.getenv("TESTPILOT_ALLOWED_DOMAINS"),
            ["www.saucedemo.com", "saucedemo.com", "localhost", "127.0.0.1"],
        )
    )
    browser: BrowserConfig = field(default_factory=BrowserConfig)
    credentials: CredentialsConfig = field(default_factory=CredentialsConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)

    def ensure_directories(self) -> None:
        """Create required runtime directories if they do not exist."""
        for directory in (
            self.reports_dir,
            self.screenshots_dir,
            self.logs_dir,
            self.data_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)


def get_config() -> AppConfig:
    """Return an initialized AppConfig with guaranteed runtime directories."""
    cfg = AppConfig()
    cfg.ensure_directories()
    return cfg
