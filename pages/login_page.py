"""Page Object for the SauceDemo Login page."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage, Locator


class LoginPage(BasePage):
    """Encapsulates locators and user actions for the login screen."""

    USERNAME_INPUT: Locator = (By.ID, "user-name")
    PASSWORD_INPUT: Locator = (By.ID, "password")
    LOGIN_BUTTON: Locator = (By.ID, "login-button")
    LOGIN_FORM: Locator = (By.CSS_SELECTOR, "form")
    ERROR_BANNER: Locator = (By.CSS_SELECTOR, "[data-test='error']")
    ERROR_DISMISS_BUTTON: Locator = (By.CSS_SELECTOR, "button.error-button")
    LOGO_HEADER: Locator = (By.CSS_SELECTOR, ".login_logo")

    def open(self, base_url: str) -> "LoginPage":
        """Open the target login URL and wait until login inputs are visible."""
        self.navigate(base_url)
        self.find_visible(self.USERNAME_INPUT)
        return self

    def enter_username(self, username: str) -> "LoginPage":
        """Enter username text into the username field."""
        self.type_text(self.USERNAME_INPUT, username)
        return self

    def enter_password(self, password: str) -> "LoginPage":
        """Enter password text into the password field."""
        self.type_text(self.PASSWORD_INPUT, password)
        return self

    def click_login(self) -> None:
        """Click the Login submit button."""
        self.click(self.LOGIN_BUTTON)

    def submit_login_form(self) -> None:
        """Submit the login form directly."""
        self.submit_form(self.LOGIN_FORM)

    def login(self, username: str, password: str) -> None:
        """Perform a full login attempt with provided credentials."""
        if username:
            self.enter_username(username)
        else:
            self.find_visible(self.USERNAME_INPUT).clear()

        if password:
            self.enter_password(password)
        else:
            self.find_visible(self.PASSWORD_INPUT).clear()

        self.click_login()

    def get_error_message(self) -> str:
        """Return the visible login validation error text."""
        return self.get_text(self.ERROR_BANNER)

    def is_error_displayed(self, timeout: int = 2) -> bool:
        """Return True if an authentication error banner is visible."""
        return self.is_visible(self.ERROR_BANNER, timeout=timeout)

    def dismiss_error(self) -> None:
        """Close the login error banner via its dismiss button."""
        self.click(self.ERROR_DISMISS_BUTTON)

    def is_loaded(self) -> bool:
        """Verify key login page elements are displayed."""
        return (
            self.is_visible(self.LOGO_HEADER)
            and self.is_visible(self.USERNAME_INPUT)
            and self.is_visible(self.PASSWORD_INPUT)
            and self.is_visible(self.LOGIN_BUTTON)
        )
