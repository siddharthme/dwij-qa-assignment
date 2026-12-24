import pytest
from playwright.sync_api import expect

from ui_automation.config.settings import settings
from ui_automation.pages.inventory_page import InventoryPage
from ui_automation.pages.login_page import LoginPage

pytestmark = pytest.mark.ui


def test_performance_glitch_user_sees_products(login_page: LoginPage):
    login_page.login("performance_glitch_user", settings.password)

    inventory = InventoryPage(login_page.page)
    # This user is deliberately slow (about 5 s), so wait on the product list
    # appearing, with a longer limit than normal, instead of sleeping.
    inventory.expect_loaded(timeout=settings.slow_user_timeout_ms)
    expect(inventory.items).not_to_have_count(0)
