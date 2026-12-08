"""Milestone 1 smoke test verifying Selenium engine, navigation, and locator primitives."""

from __future__ import annotations

import pytest
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.url_validator import UnauthorizedTargetError, validate_target_url


@pytest.mark.smoke
class TestSeleniumEngine:
    """Verify WebDriver launch, navigation, explicit waits, and URL safety controls."""

    def test_engine_launches_and_opens_target(self, driver, base_url: str) -> None:
        """Verify Selenium launches Chrome and loads the target application."""
        page = BasePage(driver)
        page.navigate(base_url)

        assert "Swag Labs" in page.get_title()
        assert page.is_visible((By.ID, "user-name"))
        assert page.is_visible((By.CSS_SELECTOR, "#password"))
        assert page.is_visible((By.XPATH, "//input[@id='login-button']"))

    def test_url_validator_blocks_unauthorized_domain(self) -> None:
        """Verify safety control rejects domains not in the authorized allowlist."""
        with pytest.raises(UnauthorizedTargetError):
            validate_target_url("https://unauthorized-example.invalid/login")
