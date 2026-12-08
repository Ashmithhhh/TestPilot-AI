"""Automated checkout workflow and form validation test suite."""

from __future__ import annotations

import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage


def _start_checkout_with_backpack(driver) -> CheckoutPage:
    """Helper to add a product, open cart, and enter Checkout Step One."""
    inventory = InventoryPage(driver)
    inventory.add_to_cart("Sauce Labs Backpack")
    inventory.open_cart()
    cart = CartPage(driver)
    cart.proceed_to_checkout()
    checkout = CheckoutPage(driver)
    checkout.wait_for_url_contains("checkout-step-one.html")
    return checkout


@pytest.mark.checkout
class TestCheckout:
    """Checkout information validation, totals, and order completion tests."""

    @pytest.mark.negative
    @pytest.mark.regression
    def test_checkout_empty_form_validation(self, logged_in_driver) -> None:
        """Verify submitting empty checkout form triggers First Name required error."""
        checkout = _start_checkout_with_backpack(logged_in_driver)
        checkout.fill_customer_info("", "", "").click_continue()

        assert checkout.is_error_displayed()
        assert "First Name is required" in checkout.get_error_message()

    @pytest.mark.negative
    @pytest.mark.regression
    def test_checkout_missing_last_name_validation(self, logged_in_driver) -> None:
        """Verify missing last name shows Last Name required validation error."""
        checkout = _start_checkout_with_backpack(logged_in_driver)
        checkout.fill_customer_info("Alex", "", "94043").click_continue()

        assert checkout.is_error_displayed()
        assert "Last Name is required" in checkout.get_error_message()

    @pytest.mark.negative
    @pytest.mark.regression
    def test_checkout_missing_postal_code_validation(self, logged_in_driver) -> None:
        """Verify missing postal code shows Postal Code required validation error."""
        checkout = _start_checkout_with_backpack(logged_in_driver)
        checkout.fill_customer_info("Alex", "Mercer", "").click_continue()

        assert checkout.is_error_displayed()
        assert "Postal Code is required" in checkout.get_error_message()

    @pytest.mark.regression
    def test_checkout_cancel_returns_to_cart(self, logged_in_driver) -> None:
        """Verify Cancel on checkout step one navigates back to the cart page."""
        checkout = _start_checkout_with_backpack(logged_in_driver)
        checkout.click_cancel()

        assert checkout.wait_for_url_contains("cart.html")
        assert CartPage(logged_in_driver).is_loaded()

    @pytest.mark.regression
    def test_checkout_overview_totals_calculation(self, logged_in_driver) -> None:
        """Verify Checkout Overview subtotal equals item sum and total equals subtotal + tax."""
        inventory = InventoryPage(logged_in_driver)
        inventory.add_to_cart("Sauce Labs Backpack")   # $29.99
        inventory.add_to_cart("Sauce Labs Bike Light")  # $9.99
        inventory.open_cart()

        CartPage(logged_in_driver).proceed_to_checkout()
        checkout = CheckoutPage(logged_in_driver)
        checkout.fill_customer_info("Jane", "Doe", "10001").click_continue()

        assert checkout.wait_for_url_contains("checkout-step-two.html")
        subtotal = checkout.get_subtotal()
        tax = checkout.get_tax()
        total = checkout.get_total()

        assert subtotal == pytest.approx(39.98, abs=0.01)
        assert tax > 0.0
        assert total == pytest.approx(subtotal + tax, abs=0.01)

    @pytest.mark.smoke
    @pytest.mark.regression
    def test_checkout_valid_order_completion(self, logged_in_driver) -> None:
        """Verify full happy-path checkout completes order and resets cart badge."""
        checkout = _start_checkout_with_backpack(logged_in_driver)
        checkout.fill_customer_info("Test", "Pilot", "560001").click_continue()
        assert checkout.wait_for_url_contains("checkout-step-two.html")

        checkout.finish_order()
        assert checkout.wait_for_url_contains("checkout-complete.html")
        assert "Thank you for your order!" in checkout.get_completion_header()

        checkout.back_home()
        inventory = InventoryPage(logged_in_driver)
        assert inventory.wait_for_url_contains("inventory.html")
        assert inventory.get_cart_badge_count() == 0
