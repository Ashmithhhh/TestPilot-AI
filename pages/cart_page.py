"""Page Object for the SauceDemo Shopping Cart page."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from selenium.webdriver.common.by import By

from pages.base_page import BasePage, Locator


@dataclass(frozen=True)
class CartItem:
    """Structured representation of a line item in the cart."""

    name: str
    description: str
    price: float
    quantity: int


class CartPage(BasePage):
    """Encapsulates locators and actions on the shopping cart screen."""

    PAGE_TITLE: Locator = (By.CSS_SELECTOR, ".title")
    CART_ITEMS: Locator = (By.CSS_SELECTOR, ".cart_item")
    ITEM_NAME: Locator = (By.CSS_SELECTOR, ".inventory_item_name")
    ITEM_DESC: Locator = (By.CSS_SELECTOR, ".inventory_item_desc")
    ITEM_PRICE: Locator = (By.CSS_SELECTOR, ".inventory_item_price")
    ITEM_QUANTITY: Locator = (By.CSS_SELECTOR, ".cart_quantity")
    CONTINUE_SHOPPING_BUTTON: Locator = (By.ID, "continue-shopping")
    CHECKOUT_BUTTON: Locator = (By.ID, "checkout")

    def is_loaded(self) -> bool:
        """Verify the cart page is loaded."""
        return (
            self.is_visible(self.PAGE_TITLE)
            and self.get_text(self.PAGE_TITLE) == "Your Cart"
        )

    def get_items(self) -> List[CartItem]:
        """Return all line items currently listed in the shopping cart."""
        rows = self.find_all_immediate(self.CART_ITEMS)
        items: List[CartItem] = []
        for row in rows:
            name = row.find_element(*self.ITEM_NAME).text.strip()
            desc = row.find_element(*self.ITEM_DESC).text.strip()
            price = float(row.find_element(*self.ITEM_PRICE).text.strip().lstrip("$"))
            qty = int(row.find_element(*self.ITEM_QUANTITY).text.strip())
            items.append(CartItem(name=name, description=desc, price=price, quantity=qty))
        return items

    def get_item_count(self) -> int:
        """Return the number of distinct item rows in the cart."""
        return len(self.find_all_immediate(self.CART_ITEMS))

    def remove_item(self, product_name: str) -> None:
        """Remove the specified product row from the cart."""
        for row in self.find_all_immediate(self.CART_ITEMS):
            if row.find_element(*self.ITEM_NAME).text.strip() == product_name:
                row.find_element(By.CSS_SELECTOR, "button.cart_button").click()
                return
        raise LookupError(f"Cart item '{product_name}' not found.")

    def continue_shopping(self) -> None:
        """Click Continue Shopping to return to the product inventory."""
        self.click(self.CONTINUE_SHOPPING_BUTTON)

    def proceed_to_checkout(self) -> None:
        """Click Checkout to start checkout step one."""
        self.click(self.CHECKOUT_BUTTON)
