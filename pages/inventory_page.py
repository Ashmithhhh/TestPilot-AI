"""Page Object for the SauceDemo Inventory (Products) page."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

from pages.base_page import BasePage, Locator


@dataclass(frozen=True)
class ProductSummary:
    """Structured representation of a product card on the inventory page."""

    name: str
    description: str
    price: float
    image_src: str
    natural_width: int


class InventoryPage(BasePage):
    """Encapsulates locators and interactions for product catalog and navigation."""

    PAGE_TITLE: Locator = (By.CSS_SELECTOR, ".title")
    INVENTORY_CONTAINER: Locator = (By.ID, "inventory_container")
    INVENTORY_ITEMS: Locator = (By.CSS_SELECTOR, ".inventory_item")
    ITEM_NAME: Locator = (By.CSS_SELECTOR, ".inventory_item_name")
    ITEM_DESC: Locator = (By.CSS_SELECTOR, ".inventory_item_desc")
    ITEM_PRICE: Locator = (By.CSS_SELECTOR, ".inventory_item_price")
    ITEM_IMAGE: Locator = (By.CSS_SELECTOR, "img.inventory_item_img")
    SORT_DROPDOWN: Locator = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    CART_LINK: Locator = (By.CSS_SELECTOR, ".shopping_cart_link")
    CART_BADGE: Locator = (By.CSS_SELECTOR, ".shopping_cart_badge")
    BURGER_MENU_BUTTON: Locator = (By.ID, "react-burger-menu-btn")
    BURGER_CLOSE_BUTTON: Locator = (By.ID, "react-burger-cross-btn")
    ALL_ITEMS_SIDEBAR_LINK: Locator = (By.ID, "inventory_sidebar_link")
    ABOUT_SIDEBAR_LINK: Locator = (By.ID, "about_sidebar_link")
    LOGOUT_SIDEBAR_LINK: Locator = (By.ID, "logout_sidebar_link")
    RESET_SIDEBAR_LINK: Locator = (By.ID, "reset_sidebar_link")
    FOOTER: Locator = (By.CSS_SELECTOR, "footer.footer")

    def is_loaded(self) -> bool:
        """Verify the inventory page is displayed with product cards."""
        return (
            self.is_visible(self.PAGE_TITLE)
            and self.get_text(self.PAGE_TITLE) == "Products"
            and len(self.find_all_present(self.INVENTORY_ITEMS)) > 0
        )

    def get_page_heading(self) -> str:
        """Return the page heading text (expected: 'Products')."""
        return self.get_text(self.PAGE_TITLE)

    def wait_for_images_complete(self, timeout: int = 10) -> None:
        """Wait until all product <img> elements finish loading (success or 404)."""
        self._custom_wait(timeout).until(
            lambda drv: drv.execute_script(
                "const imgs = Array.from(document.querySelectorAll('img.inventory_item_img'));"
                "return imgs.length > 0 && imgs.every(img => img.complete);"
            )
        )

    def get_all_products(self) -> List[ProductSummary]:
        """Extract product metadata and image load status for every inventory card."""
        cards = self.find_all_present(self.INVENTORY_ITEMS)
        products: List[ProductSummary] = []
        for card in cards:
            name = card.find_element(*self.ITEM_NAME).text.strip()
            desc = card.find_element(*self.ITEM_DESC).text.strip()
            price_raw = card.find_element(*self.ITEM_PRICE).text.strip().lstrip("$")
            img = card.find_element(*self.ITEM_IMAGE)
            src = img.get_attribute("src") or ""
            natural_width = int(
                self.execute_script("return arguments[0].naturalWidth || 0;", img) or 0
            )
            products.append(
                ProductSummary(
                    name=name,
                    description=desc,
                    price=float(price_raw),
                    image_src=src,
                    natural_width=natural_width,
                )
            )
        return products

    def get_product_names(self) -> List[str]:
        """Return ordered product names currently displayed."""
        return [
            el.text.strip()
            for el in self.find_all_present(self.ITEM_NAME)
        ]

    def get_product_prices(self) -> List[float]:
        """Return ordered numeric product prices currently displayed."""
        return [
            float(el.text.strip().lstrip("$"))
            for el in self.find_all_present(self.ITEM_PRICE)
        ]

    def sort_by(self, sort_value: str) -> None:
        """Select a sort option by value ('az', 'za', 'lohi', 'hilo')."""
        self.select_by_value(self.SORT_DROPDOWN, sort_value)

    def _find_card_by_name(self, product_name: str) -> WebElement:
        """Locate a specific inventory card element by exact product name."""
        for card in self.find_all_present(self.INVENTORY_ITEMS):
            title = card.find_element(*self.ITEM_NAME).text.strip()
            if title == product_name:
                return card
        raise LookupError(f"Product '{product_name}' not found on inventory page.")

    def add_to_cart(self, product_name: str) -> None:
        """Click Add to cart button for the given product name."""
        card = self._find_card_by_name(product_name)
        button = card.find_element(By.CSS_SELECTOR, "button.btn_inventory")
        if button.text.strip().lower() == "add to cart":
            button.click()

    def remove_from_cart(self, product_name: str) -> None:
        """Click Remove button for the given product name."""
        card = self._find_card_by_name(product_name)
        button = card.find_element(By.CSS_SELECTOR, "button.btn_inventory")
        if button.text.strip().lower() == "remove":
            button.click()

    def get_product_button_label(self, product_name: str) -> str:
        """Return current action button label ('Add to cart' or 'Remove') for a product."""
        card = self._find_card_by_name(product_name)
        return card.find_element(By.CSS_SELECTOR, "button.btn_inventory").text.strip()

    def get_cart_badge_count(self) -> int:
        """Return the integer cart badge count, or 0 if badge is absent."""
        for _ in range(2):
            badges = self.find_all_immediate(self.CART_BADGE)
            if not badges:
                return 0
            try:
                return int(badges[0].text.strip())
            except Exception:
                continue
        return 0

    def open_cart(self) -> None:
        """Navigate to the shopping cart page."""
        self.click(self.CART_LINK)

    def open_product_detail(self, product_name: str) -> None:
        """Click on a product title to navigate to its detail view."""
        card = self._find_card_by_name(product_name)
        card.find_element(*self.ITEM_NAME).click()

    def open_sidebar_menu(self) -> None:
        """Open the left navigation drawer."""
        self.click(self.BURGER_MENU_BUTTON)
        self.find_visible(self.LOGOUT_SIDEBAR_LINK)

    def logout(self) -> None:
        """Open the sidebar drawer and click Logout."""
        self.open_sidebar_menu()
        self.click(self.LOGOUT_SIDEBAR_LINK)
