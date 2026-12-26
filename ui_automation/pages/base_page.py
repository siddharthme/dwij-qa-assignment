from playwright.sync_api import Locator, Page


class BasePage:
    """Shared parts of every screen: the page handle and the header cart."""

    # Relative to the context's base URL, both in open() and in to_have_url(self.PATH).
    PATH = "/"

    def __init__(self, page: Page):
        self.page = page
        self.cart_link: Locator = page.get_by_test_id("shopping-cart-link")
        self.cart_badge: Locator = page.get_by_test_id("shopping-cart-badge")

    def open(self):
        # The browser context carries the base URL, so only the path is needed here.
        self.page.goto(self.PATH)
        return self
