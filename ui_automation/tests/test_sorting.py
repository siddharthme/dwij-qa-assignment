import pytest

from ui_automation.pages.inventory_page import InventoryPage, SortOption

pytestmark = pytest.mark.ui


def test_sort_by_price_low_to_high(inventory_page: InventoryPage):
    prices_before = inventory_page.prices()
    inventory_page.sort_by(SortOption.PRICE_LOW_TO_HIGH)

    prices = inventory_page.prices()
    shown = [str(price) for price in prices]

    # With fewer than two prices, "ascending" would pass without proving anything.
    assert len(prices) >= 2, f"Expected at least two products to compare, got {shown}"
    # Comparing with the original prices also catches a product lost or repeated by sorting.
    assert prices == sorted(prices_before), f"Prices are not the full list in ascending order: {shown}"
