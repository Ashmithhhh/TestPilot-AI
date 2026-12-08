"""Automated login test suite covering positive, negative, and boundary cases."""

from __future__ import annotations

import pytest

from pages.login_page import LoginPage


@pytest.mark.login
class TestLogin:
    """Authentication and login form validation tests against SauceDemo."""

    @pytest.mark.smoke
    @pytest.mark.regression
    def test_login_valid_standard_user(self, driver, base_url: str, app_config) -> None:
        """Verify valid standard_user credentials authenticate and redirect to inventory."""
        login_page = LoginPage(driver).open(base_url)
        creds = app_config.credentials
        login_page.login(creds.standard_user, creds.password)

        assert login_page.wait_for_url_contains("inventory.html")
        assert "inventory.html" in login_page.get_current_url()

    @pytest.mark.negative
    @pytest.mark.regression
    def test_login_invalid_credentials(self, driver, base_url: str) -> None:
        """Verify invalid username/password combination displays credential mismatch error."""
        login_page = LoginPage(driver).open(base_url)
        login_page.login("invalid_user", "wrong_password")

        assert login_page.is_error_displayed()
        error = login_page.get_error_message()
        assert "Username and password do not match" in error

    @pytest.mark.negative
    @pytest.mark.regression
    def test_login_empty_username(self, driver, base_url: str, app_config) -> None:
        """Verify submitting an empty username shows required username validation."""
        login_page = LoginPage(driver).open(base_url)
        login_page.login("", app_config.credentials.password)

        assert login_page.is_error_displayed()
        assert "Username is required" in login_page.get_error_message()

    @pytest.mark.negative
    @pytest.mark.regression
    def test_login_empty_password(self, driver, base_url: str, app_config) -> None:
        """Verify submitting an empty password shows required password validation."""
        login_page = LoginPage(driver).open(base_url)
        login_page.login(app_config.credentials.standard_user, "")

        assert login_page.is_error_displayed()
        assert "Password is required" in login_page.get_error_message()

    @pytest.mark.negative
    @pytest.mark.regression
    def test_login_both_fields_empty(self, driver, base_url: str) -> None:
        """Boundary test: submitting completely empty login form triggers username error."""
        login_page = LoginPage(driver).open(base_url)
        login_page.login("", "")

        assert login_page.is_error_displayed()
        assert "Username is required" in login_page.get_error_message()

    @pytest.mark.negative
    @pytest.mark.regression
    def test_login_locked_out_user(self, driver, base_url: str, app_config) -> None:
        """Verify locked_out_user is blocked with explicit lock message."""
        login_page = LoginPage(driver).open(base_url)
        creds = app_config.credentials
        login_page.login(creds.locked_user, creds.password)

        assert login_page.is_error_displayed()
        assert "Sorry, this user has been locked out" in login_page.get_error_message()

    @pytest.mark.negative
    @pytest.mark.regression
    def test_login_error_banner_can_be_dismissed(self, driver, base_url: str) -> None:
        """Verify clicking the error dismiss icon hides the login error message."""
        login_page = LoginPage(driver).open(base_url)
        login_page.login("", "")
        assert login_page.is_error_displayed()

        login_page.dismiss_error()
        assert not login_page.is_error_displayed(timeout=1)

    @pytest.mark.negative
    @pytest.mark.regression
    def test_login_whitespace_credentials_boundary(self, driver, base_url: str) -> None:
        """Boundary test: whitespace-only credentials are rejected as invalid."""
        login_page = LoginPage(driver).open(base_url)
        login_page.login("   ", "   ")

        assert login_page.is_error_displayed()
        assert "Username and password do not match" in login_page.get_error_message()
