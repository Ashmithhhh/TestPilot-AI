"""Automated inventory tests covering visibility, sorting, descriptions, and cart controls."""

from __future__ import annotations

import pytest
from selenium.webdriver.common.by import By

from pages.inventory_page import InventoryPage


@pytest.mark.inventory
class TestInventory:
    """Inventory catalog and product interaction test scenarios."""

    @pytest.mark.smoke
    @pytest.mark.regression
    def test_inventory_products_visible(self, logged_in_driver) -> None:
        """Verify all 6 catalog products are rendered and visible."""
        inventory = InventoryPage(logged_in_driver)
        assert inventory.is_loaded()
        products = inventory.get_all_products()
        assert len(products) == 6

    @pytest.mark.regression
    def test_inventory_product_descriptions_and_prices_valid(
        self, logged_in_driver
    ) -> None:
        """Verify every product has a non-empty name, description, and positive price."""
        inventory = InventoryPage(logged_in_driver)
        products = inventory.get_all_products()

        for product in products:
            assert len(product.name) > 0
            assert len(product.description) > 10
            assert product.price > 0.0

    @pytest.mark.regression
    def test_inventory_sort_name_az_and_za(self, logged_in_driver) -> None:
        """Verify alphabetical sorting (A-to-Z and Z-to-A) orders product names accurately."""
        inventory = InventoryPage(logged_in_driver)

        inventory.sort_by("az")
        names_az = inventory.get_product_names()
        assert names_az == sorted(names_az)

        inventory.sort_by("za")
        names_za = inventory.get_product_names()
        assert names_za == sorted(names_za, reverse=True)

    @pytest.mark.regression
    def test_inventory_sort_price_low_to_high_and_high_to_low(
        self, logged_in_driver
    ) -> None:
        """Verify price sorting (lohi and hilo) orders products numerically."""
        inventory = InventoryPage(logged_in_driver)

        inventory.sort_by("lohi")
        prices_lohi = inventory.get_product_prices()
        assert prices_lohi == sorted(prices_lohi)

        inventory.sort_by("hilo")
        prices_hilo = inventory.get_product_prices()
        assert prices_hilo == sorted(prices_hilo, reverse=True)

    @pytest.mark.smoke
    @pytest.mark.regression
    def test_inventory_add_multiple_items_updates_cart_badge(
        self, logged_in_driver
    ) -> None:
        """Verify adding products updates button state to Remove and increments cart badge."""
        inventory = InventoryPage(logged_in_driver)
        assert inventory.get_cart_badge_count() == 0

        inventory.add_to_cart("Sauce Labs Backpack")
        assert inventory.get_cart_badge_count() == 1
        assert inventory.get_product_button_label("Sauce Labs Backpack") == "Remove"

        inventory.add_to_cart("Sauce Labs Bike Light")
        assert inventory.get_cart_badge_count() == 2
        assert inventory.get_product_button_label("Sauce Labs Bike Light") == "Remove"

    @pytest.mark.regression
    def test_inventory_remove_item_decrements_cart_badge(
        self, logged_in_driver
    ) -> None:
        """Verify removing a product from inventory restores Add to cart and updates badge."""
        inventory = InventoryPage(logged_in_driver)
        inventory.add_to_cart("Sauce Labs Backpack")
        inventory.add_to_cart("Sauce Labs Bolt T-Shirt")
        assert inventory.get_cart_badge_count() == 2

        inventory.remove_from_cart("Sauce Labs Backpack")
        assert inventory.get_cart_badge_count() == 1
        assert inventory.get_product_button_label("Sauce Labs Backpack") == "Add to cart"

        inventory.remove_from_cart("Sauce Labs Bolt T-Shirt")
        assert inventory.get_cart_badge_count() == 0

    @pytest.mark.regression
    def test_inventory_product_detail_navigation_and_back(
        self, logged_in_driver
    ) -> None:
        """Verify clicking a product title opens its detail page and Back returns to catalog."""
        inventory = InventoryPage(logged_in_driver)
        inventory.open_product_detail("Sauce Labs Fleece Jacket")

        assert inventory.wait_for_url_contains("inventory-item.html")
        detail_name = inventory.get_text((By.CSS_SELECTOR, ".inventory_details_name"))
        assert detail_name == "Sauce Labs Fleece Jacket"

        inventory.click((By.ID, "back-to-products"))
        assert inventory.wait_for_url_contains("inventory.html")
        assert inventory.is_loaded()
