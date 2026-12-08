"""Automated shopping cart test scenarios."""

from __future__ import annotations

import pytest

from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage


@pytest.mark.cart
class TestCart:
    """Shopping cart item accuracy, removal, empty state, and navigation tests."""

    @pytest.mark.smoke
    @pytest.mark.regression
    def test_cart_displays_correct_item_count(self, logged_in_driver) -> None:
        """Verify cart lists the exact number of items added from inventory."""
        inventory = InventoryPage(logged_in_driver)
        inventory.add_to_cart("Sauce Labs Backpack")
        inventory.add_to_cart("Sauce Labs Onesie")
        inventory.open_cart()

        cart = CartPage(logged_in_driver)
        assert cart.is_loaded()
        assert cart.get_item_count() == 2

    @pytest.mark.regression
    def test_cart_preserves_product_details(self, logged_in_driver) -> None:
        """Verify cart preserves exact product title, description, price, and quantity."""
        inventory = InventoryPage(logged_in_driver)
        expected_product = next(
            p for p in inventory.get_all_products() if p.name == "Sauce Labs Backpack"
        )
        inventory.add_to_cart("Sauce Labs Backpack")
        inventory.open_cart()

        cart = CartPage(logged_in_driver)
        items = cart.get_items()
        assert len(items) == 1
        assert items[0].name == expected_product.name
        assert items[0].description == expected_product.description
        assert items[0].price == expected_product.price
        assert items[0].quantity == 1

    @pytest.mark.regression
    def test_cart_remove_item_updates_items_and_badge(self, logged_in_driver) -> None:
        """Verify removing an item from the cart updates both cart rows and header badge."""
        inventory = InventoryPage(logged_in_driver)
        inventory.add_to_cart("Sauce Labs Backpack")
        inventory.add_to_cart("Sauce Labs Bike Light")
        inventory.open_cart()

        cart = CartPage(logged_in_driver)
        cart.remove_item("Sauce Labs Backpack")
        remaining = cart.get_items()
        assert len(remaining) == 1
        assert remaining[0].name == "Sauce Labs Bike Light"
        assert inventory.get_cart_badge_count() == 1

    @pytest.mark.negative
    @pytest.mark.regression
    def test_cart_empty_state_validation(self, logged_in_driver) -> None:
        """Boundary test: opening cart with zero items shows empty item list and no badge."""
        inventory = InventoryPage(logged_in_driver)
        inventory.open_cart()

        cart = CartPage(logged_in_driver)
        assert cart.is_loaded()
        assert cart.get_item_count() == 0
        assert inventory.get_cart_badge_count() == 0

    @pytest.mark.regression
    def test_cart_continue_shopping_navigates_to_inventory(
        self, logged_in_driver
    ) -> None:
        """Verify Continue Shopping button returns the user to the inventory page."""
        inventory = InventoryPage(logged_in_driver)
        inventory.add_to_cart("Sauce Labs Backpack")
        inventory.open_cart()

        cart = CartPage(logged_in_driver)
        cart.continue_shopping()
        assert inventory.wait_for_url_contains("inventory.html")
        assert inventory.get_cart_badge_count() == 1
