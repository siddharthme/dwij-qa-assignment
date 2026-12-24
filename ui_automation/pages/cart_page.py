import re

from playwright.sync_api import Page, expect

from ui_automation.pages.base_page import BasePage
from ui_automation.pages.checkout_pages import CheckoutInfoPage


class CartPage(BasePage):
    PATH = "/cart.html"

    def __init__(self, page: Page):
        super().__init__(page)
        self.items = page.get_by_test_id("inventory-item")
        self.checkout_button = page.get_by_test_id("checkout")

    def expect_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/cart\.html$"))
        expect(self.checkout_button).to_be_visible()

    def start_checkout(self) -> CheckoutInfoPage:
        self.checkout_button.click()
        info = CheckoutInfoPage(self.page)
        info.expect_loaded()
        return info
