import pytest

from ui_automation.pages.inventory_page import InventoryPage, SortOption

pytestmark = pytest.mark.ui


def test_sort_by_price_low_to_high(inventory_page: InventoryPage):
    inventory_page.sort_by(SortOption.PRICE_LOW_TO_HIGH)

    prices = inventory_page.prices()
    shown = [str(price) for price in prices]

    # With fewer than two prices, "ascending" would pass without proving anything.
    assert len(prices) >= 2, f"Expected at least two products to compare, got {shown}"
    assert prices == sorted(prices), f"Prices are not in ascending order: {shown}"
