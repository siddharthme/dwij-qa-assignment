import re
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from playwright.sync_api import Page, expect

from ui_automation.pages.base_page import BasePage
from ui_automation.pages.cart_page import CartPage
from ui_automation.utils.money import parse_amount


class SortOption(str, Enum):
    """Values of the sort dropdown's <option> elements."""

    NAME_A_TO_Z = "az"
    NAME_Z_TO_A = "za"
    PRICE_LOW_TO_HIGH = "lohi"
    PRICE_HIGH_TO_LOW = "hilo"


@dataclass(frozen=True)
class Product:
    name: str
    price: Decimal


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    def __init__(self, page: Page):
        super().__init__(page)
        self.title = page.get_by_test_id("title")
        self.items = page.get_by_test_id("inventory-item")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.sort_dropdown = page.get_by_test_id("product-sort-container")

    def expect_loaded(self, timeout: float | None = None) -> None:
        """Wait until the product list is on screen.

        Each check retries until it passes or the timeout ends; there is no sleep.
        """
        expect(self.page).to_have_url(re.compile(r"/inventory\.html$"), timeout=timeout)
        expect(self.title).to_have_text("Products", timeout=timeout)
        expect(self.items.first).to_be_visible(timeout=timeout)

    def sort_by(self, option: SortOption) -> None:
        self.sort_dropdown.select_option(option.value)
        # Wait for the dropdown to report the new choice before reading the list.
        expect(self.sort_dropdown).to_have_value(option.value)

    def prices(self) -> list[Decimal]:
        expect(self.items.first).to_be_visible()
        return [parse_amount(text) for text in self.item_prices.all_inner_texts()]

    def add_products_to_cart(self, count: int) -> list[Product]:
        """Add the first ``count`` products and return their names and prices."""
        expect(self.items.first).to_be_visible()
        available = self.items.count()
        if available < count:
            raise ValueError(f"Asked for {count} products but only {available} are listed")

        added = []
        for index in range(count):
            item = self.items.nth(index)
            name = item.get_by_test_id("inventory-item-name").inner_text()
            price = parse_amount(item.get_by_test_id("inventory-item-price").inner_text())
            item.get_by_role("button", name="Add to cart").click()
            # The button turns into "Remove" once the product is in the cart.
            expect(item.get_by_role("button", name="Remove")).to_be_visible()
            added.append(Product(name=name, price=price))
        return added

    def open_cart(self) -> CartPage:
        self.cart_link.click()
        cart = CartPage(self.page)
        cart.expect_loaded()
        return cart
