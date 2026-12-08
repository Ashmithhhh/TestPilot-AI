"""Page Object for the SauceDemo Checkout workflow (Info, Overview, Complete)."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage, Locator


class CheckoutPage(BasePage):
    """Encapsulates all three stages of the SauceDemo checkout flow."""

    PAGE_TITLE: Locator = (By.CSS_SELECTOR, ".title")

    # Step 1: Checkout Information
    FIRST_NAME_INPUT: Locator = (By.ID, "first-name")
    LAST_NAME_INPUT: Locator = (By.ID, "last-name")
    POSTAL_CODE_INPUT: Locator = (By.ID, "postal-code")
    CONTINUE_BUTTON: Locator = (By.ID, "continue")
    CANCEL_BUTTON: Locator = (By.ID, "cancel")
    ERROR_BANNER: Locator = (By.CSS_SELECTOR, "[data-test='error']")

    # Step 2: Checkout Overview
    SUMMARY_ITEMS: Locator = (By.CSS_SELECTOR, ".cart_item")
    SUBTOTAL_LABEL: Locator = (By.CSS_SELECTOR, ".summary_subtotal_label")
    TAX_LABEL: Locator = (By.CSS_SELECTOR, ".summary_tax_label")
    TOTAL_LABEL: Locator = (By.CSS_SELECTOR, ".summary_total_label")
    FINISH_BUTTON: Locator = (By.ID, "finish")

    # Step 3: Order Complete
    COMPLETE_HEADER: Locator = (By.CSS_SELECTOR, ".complete-header")
    COMPLETE_TEXT: Locator = (By.CSS_SELECTOR, ".complete-text")
    BACK_HOME_BUTTON: Locator = (By.ID, "back-to-products")

    def get_heading(self) -> str:
        """Return current checkout step heading."""
        return self.get_text(self.PAGE_TITLE)

    def fill_customer_info(
        self, first_name: str, last_name: str, postal_code: str
    ) -> "CheckoutPage":
        """Fill checkout customer information fields."""
        if first_name:
            self.type_text(self.FIRST_NAME_INPUT, first_name)
        else:
            self.find_visible(self.FIRST_NAME_INPUT).clear()

        if last_name:
            self.type_text(self.LAST_NAME_INPUT, last_name)
        else:
            self.find_visible(self.LAST_NAME_INPUT).clear()

        if postal_code:
            self.type_text(self.POSTAL_CODE_INPUT, postal_code)
        else:
            self.find_visible(self.POSTAL_CODE_INPUT).clear()

        return self

    def click_continue(self) -> None:
        """Submit Step 1 information to move to Checkout Overview."""
        self.click(self.CONTINUE_BUTTON)

    def click_cancel(self) -> None:
        """Cancel checkout and return to the previous page."""
        self.click(self.CANCEL_BUTTON)

    def get_error_message(self) -> str:
        """Return visible form validation error message."""
        return self.get_text(self.ERROR_BANNER)

    def is_error_displayed(self, timeout: int = 2) -> bool:
        """Return True if a checkout form error banner is visible."""
        return self.is_visible(self.ERROR_BANNER, timeout=timeout)

    def get_subtotal(self) -> float:
        """Parse numeric item subtotal from Checkout Overview."""
        raw = self.get_text(self.SUBTOTAL_LABEL)
        return float(raw.split("$")[-1])

    def get_tax(self) -> float:
        """Parse numeric tax amount from Checkout Overview."""
        raw = self.get_text(self.TAX_LABEL)
        return float(raw.split("$")[-1])

    def get_total(self) -> float:
        """Parse numeric total amount from Checkout Overview."""
        raw = self.get_text(self.TOTAL_LABEL)
        return float(raw.split("$")[-1])

    def finish_order(self) -> None:
        """Click Finish on Checkout Overview to place the order."""
        self.click(self.FINISH_BUTTON)

    def get_completion_header(self) -> str:
        """Return order confirmation header text."""
        return self.get_text(self.COMPLETE_HEADER)

    def back_home(self) -> None:
        """Click Back Home after order completion."""
        self.click(self.BACK_HOME_BUTTON)
