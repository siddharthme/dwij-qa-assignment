"""The three checkout screens: your information, overview and complete."""

import re
from decimal import Decimal

from playwright.sync_api import Page, expect

from ui_automation.pages.base_page import BasePage
from ui_automation.utils.money import parse_amount


class CheckoutInfoPage(BasePage):
    PATH = "/checkout-step-one.html"

    def __init__(self, page: Page):
        super().__init__(page)
        self.first_name_input = page.get_by_test_id("firstName")
        self.last_name_input = page.get_by_test_id("lastName")
        self.postal_code_input = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")

    def expect_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/checkout-step-one\.html$"))
        expect(self.first_name_input).to_be_visible()

    def submit(self, first_name: str, last_name: str, postal_code: str) -> "CheckoutOverviewPage":
        self.first_name_input.fill(first_name)
        self.last_name_input.fill(last_name)
        self.postal_code_input.fill(postal_code)
        self.continue_button.click()
        overview = CheckoutOverviewPage(self.page)
        overview.expect_loaded()
        return overview


class CheckoutOverviewPage(BasePage):
    PATH = "/checkout-step-two.html"

    def __init__(self, page: Page):
        super().__init__(page)
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_total_label = page.get_by_test_id("subtotal-label")
        self.tax_label = page.get_by_test_id("tax-label")
        self.total_label = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_test_id("finish")

    def expect_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/checkout-step-two\.html$"))
        expect(self.total_label).to_be_visible()

    def names(self) -> list[str]:
        return self.item_names.all_inner_texts()

    def item_total(self) -> Decimal:
        return parse_amount(self.item_total_label.inner_text())

    def tax(self) -> Decimal:
        return parse_amount(self.tax_label.inner_text())

    def total(self) -> Decimal:
        return parse_amount(self.total_label.inner_text())

    def finish(self) -> "CheckoutCompletePage":
        self.finish_button.click()
        complete = CheckoutCompletePage(self.page)
        complete.expect_loaded()
        return complete


class CheckoutCompletePage(BasePage):
    PATH = "/checkout-complete.html"

    def __init__(self, page: Page):
        super().__init__(page)
        self.header = page.get_by_test_id("complete-header")

    def expect_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/checkout-complete\.html$"))
        expect(self.header).to_be_visible()
