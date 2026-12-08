"""Selenium WebDriver factory using Selenium Manager for Chrome lifecycle management."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from typing import Any, Dict, Optional

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.remote.webdriver import WebDriver

from utils.config import BrowserConfig, get_config
from utils.logger import get_logger

logger = get_logger("driver_factory")


@dataclass(frozen=True)
class BrowserInfo:
    """Captured runtime browser metadata for bug reporting and analytics."""

    browser_name: str
    browser_version: str
    platform_name: str
    headless: bool

    def to_dict(self) -> Dict[str, Any]:
        """Serialize browser metadata to a dictionary."""
        return {
            "browser_name": self.browser_name,
            "browser_version": self.browser_version,
            "platform_name": self.platform_name,
            "headless": self.headless,
        }


class DriverFactory:
    """Factory responsible for configuring and launching WebDriver sessions."""

    @staticmethod
    def _detect_chrome_binary() -> Optional[str]:
        """Locate Chrome binary across Windows and Linux if explicitly present."""
        env_binary = os.getenv("CHROME_BIN")
        if env_binary and os.path.exists(env_binary):
            return env_binary

        candidates = [
            shutil.which("google-chrome"),
            shutil.which("chromium"),
            shutil.which("chromium-browser"),
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            "/usr/bin/google-chrome",
            "/usr/bin/chromium",
            "/usr/bin/chromium-browser",
        ]
        for candidate in candidates:
            if candidate and os.path.exists(candidate):
                return candidate
        return None

    @classmethod
    def build_chrome_options(cls, config: BrowserConfig) -> ChromeOptions:
        """Build standardized ChromeOptions with stability and CI/Linux compatibility."""
        options = ChromeOptions()
        if config.headless:
            options.add_argument("--headless=new")

        options.add_argument(f"--window-size={config.window_width},{config.window_height}")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-infobars")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-features=PasswordLeakDetection")
        options.add_argument("--remote-allow-origins=*")

        prefs = {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        }
        options.add_experimental_option("prefs", prefs)
        options.add_experimental_option("excludeSwitches", ["enable-logging"])

        binary_path = cls._detect_chrome_binary()
        if binary_path:
            options.binary_location = binary_path

        return options

    @classmethod
    def create_driver(cls, browser_config: Optional[BrowserConfig] = None) -> WebDriver:
        """Create and configure a Selenium WebDriver instance via Selenium Manager."""
        cfg = browser_config or get_config().browser
        if cfg.browser != "chrome":
            raise ValueError(
                f"Unsupported browser '{cfg.browser}'. Currently supported: chrome."
            )

        options = cls.build_chrome_options(cfg)
        logger.info(
            "Launching Chrome WebDriver (headless=%s, timeout=%ss, viewport=%dx%d)",
            cfg.headless,
            cfg.explicit_timeout,
            cfg.window_width,
            cfg.window_height,
        )

        try:
            driver = webdriver.Chrome(options=options)
            driver.set_page_load_timeout(cfg.page_load_timeout)
            if not cfg.headless:
                driver.set_window_size(cfg.window_width, cfg.window_height)
            logger.info(
                "Chrome WebDriver started successfully: version=%s",
                driver.capabilities.get("browserVersion", "unknown"),
            )
            return driver
        except WebDriverException as exc:
            logger.exception("Failed to initialize Chrome WebDriver: %s", exc)
            raise

    @staticmethod
    def get_browser_info(
        driver: WebDriver,
        headless: bool = True,
    ) -> BrowserInfo:
        """Extract browser metadata from an active WebDriver session."""
        caps = getattr(driver, "capabilities", {}) or {}
        return BrowserInfo(
            browser_name=str(caps.get("browserName", "chrome")),
            browser_version=str(caps.get("browserVersion", "unknown")),
            platform_name=str(caps.get("platformName", os.name)),
            headless=headless,
        )
