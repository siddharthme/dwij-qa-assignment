"""Browser fixtures shared by all UI tests.

- One browser per test session (fast), one fresh context per test, so cookies
  and the cart in localStorage never leak between tests.
- Base URL, browser and timeouts come from ui_automation/config/settings.py.
- When a test fails, a full-page screenshot is saved under artifacts/screenshots/.
"""

import re
from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Error, Page, expect, sync_playwright

from ui_automation.config.settings import settings
from ui_automation.pages.inventory_page import InventoryPage
from ui_automation.pages.login_page import LoginPage

SCREENSHOT_DIR = Path("artifacts") / "screenshots"


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as playwright:
        # Sauce Demo marks elements with data-test="...", so get_by_test_id() uses it.
        playwright.selectors.set_test_id_attribute("data-test")
        expect.set_options(timeout=settings.timeout_ms)
        browser = getattr(playwright, settings.browser).launch(headless=settings.headless)
        yield browser
        browser.close()


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    context = browser.new_context(base_url=settings.base_url)
    context.set_default_timeout(settings.timeout_ms)
    page = context.new_page()
    yield page
    context.close()


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def inventory_page(login_page: LoginPage) -> InventoryPage:
    """Start a test already logged in as standard_user, on the product list."""
    login_page.login("standard_user", settings.password)
    inventory = InventoryPage(login_page.page)
    inventory.expect_loaded()
    return inventory


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot when a test (or its setup) fails, and show its path."""
    outcome = yield
    report = outcome.get_result()
    if report.when not in ("setup", "call") or not report.failed:
        return
    page = item.funcargs.get("page")
    if page is None or page.is_closed():
        return
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    file_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", item.nodeid) + ".png"
    path = SCREENSHOT_DIR / file_name
    try:
        page.screenshot(path=str(path), full_page=True)
    except Error as error:
        # An error raised here would abort the whole run and hide the real failure.
        report.sections.append(("Screenshot", f"Could not be saved: {error}"))
        return
    report.sections.append(("Screenshot", f"Saved to {path}"))
