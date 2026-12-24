import pytest
from playwright.sync_api import expect

from ui_automation.data.loader import LoginCase, load_login_cases
from ui_automation.pages.inventory_page import InventoryPage
from ui_automation.pages.login_page import LoginPage

pytestmark = pytest.mark.ui


@pytest.mark.parametrize("case", load_login_cases(), ids=lambda case: case.case_id)
def test_login(login_page: LoginPage, case: LoginCase):
    login_page.login(case.username, case.password)

    if case.expected_error is None:
        InventoryPage(login_page.page).expect_loaded()
        expect(login_page.error_message).to_be_hidden()
    else:
        expect(login_page.error_message).to_have_text(case.expected_error)
        # A rejected login must keep the user on the login screen.
        expect(login_page.login_button).to_be_visible()
