"""Automated UI validation suite checking elements, visibility, navigation, titles, and images."""

from __future__ import annotations

import pytest
from selenium.webdriver.common.by import By

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@pytest.mark.ui
class TestUIValidation:
    """UI health, asset integrity, element visibility, and navigation checks."""

    @pytest.mark.regression
    def test_ui_login_required_elements_present_and_visible(
        self, driver, base_url: str
    ) -> None:
        """Verify essential login form elements are present and visible on initial load."""
        login_page = LoginPage(driver).open(base_url)
        assert login_page.is_loaded()
        assert not login_page.is_error_displayed(timeout=1)

    @pytest.mark.regression
    def test_ui_hidden_sidebar_links_invisible_until_opened(
        self, logged_in_driver
    ) -> None:
        """Verify sidebar navigation links stay hidden until menu drawer is toggled open."""
        inventory = InventoryPage(logged_in_driver)
        assert not inventory.is_visible(inventory.LOGOUT_SIDEBAR_LINK, timeout=1)

        inventory.open_sidebar_menu()
        assert inventory.is_visible(inventory.LOGOUT_SIDEBAR_LINK, timeout=3)
        assert inventory.is_visible(inventory.ALL_ITEMS_SIDEBAR_LINK, timeout=3)
        assert inventory.is_visible(inventory.RESET_SIDEBAR_LINK, timeout=3)

    @pytest.mark.regression
    def test_ui_internal_navigation_and_logout_flow(self, logged_in_driver) -> None:
        """Verify internal navigation between cart, inventory, and logout redirects."""
        inventory = InventoryPage(logged_in_driver)
        inventory.open_cart()
        assert inventory.wait_for_url_contains("cart.html")

        inventory.open_sidebar_menu()
        inventory.click(inventory.ALL_ITEMS_SIDEBAR_LINK)
        assert inventory.wait_for_url_contains("inventory.html")

        inventory.logout()
        assert LoginPage(logged_in_driver).is_loaded()

    @pytest.mark.regression
    def test_ui_page_titles_consistent_across_pages(self, logged_in_driver) -> None:
        """Verify document title remains 'Swag Labs' across inventory and cart views."""
        inventory = InventoryPage(logged_in_driver)
        assert inventory.get_title() == "Swag Labs"

        inventory.open_cart()
        assert inventory.wait_for_url_contains("cart.html")
        assert inventory.get_title() == "Swag Labs"

    @pytest.mark.smoke
    @pytest.mark.regression
    def test_ui_all_product_images_loaded_and_unique(self, logged_in_driver) -> None:
        """Verify every catalog image loads cleanly (naturalWidth > 0) with unique sources."""
        inventory = InventoryPage(logged_in_driver)
        inventory.wait_for_images_complete()
        products = inventory.get_all_products()

        assert len(products) == 6
        image_sources = []
        for product in products:
            assert product.image_src, f"Missing image src for {product.name}"
            assert product.natural_width > 0, (
                f"Broken image resource for {product.name}: {product.image_src}"
            )
            image_sources.append(product.image_src)

        assert len(set(image_sources)) == len(products), (
            "Duplicate product image resources detected across distinct catalog items."
        )

    @pytest.mark.regression
    def test_ui_header_footer_and_sort_controls_visible(self, logged_in_driver) -> None:
        """Verify primary layout landmarks (header, cart icon, sort dropdown, footer) render."""
        inventory = InventoryPage(logged_in_driver)
        assert inventory.is_visible((By.CSS_SELECTOR, ".primary_header"))
        assert inventory.is_visible(inventory.CART_LINK)
        assert inventory.is_visible(inventory.SORT_DROPDOWN)
        assert inventory.is_visible(inventory.FOOTER)
