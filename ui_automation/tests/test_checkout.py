import pytest
from playwright.sync_api import expect

from ui_automation.data.checkout import TEST_CUSTOMER
from ui_automation.pages.inventory_page import InventoryPage

pytestmark = pytest.mark.ui

PRODUCTS_TO_BUY = 2


def test_checkout_totals_add_up(inventory_page: InventoryPage):
    added = inventory_page.add_products_to_cart(PRODUCTS_TO_BUY)
    expect(inventory_page.cart_badge).to_have_text(str(PRODUCTS_TO_BUY))

    overview = (
        inventory_page.open_cart()
        .start_checkout()
        .submit(TEST_CUSTOMER.first_name, TEST_CUSTOMER.last_name, TEST_CUSTOMER.postal_code)
    )

    # The overview must list exactly the products that were added.
    assert sorted(overview.names()) == sorted(p.name for p in added)

    item_total, tax, total = overview.item_total(), overview.tax(), overview.total()
    expected_item_total = sum(p.price for p in added)
    assert item_total == expected_item_total, (
        f"Item total {item_total} != sum of added prices {expected_item_total} "
        f"({', '.join(f'{p.name}: {p.price}' for p in added)})"
    )
    assert total == item_total + tax, (
        f"Total {total} != item total {item_total} + tax {tax} (= {item_total + tax})"
    )

    complete = overview.finish()
    expect(complete.header).to_have_text("Thank you for your order!")
