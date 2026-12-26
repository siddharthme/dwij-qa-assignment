from decimal import Decimal

import pytest

from ui_automation.utils.money import parse_amount


@pytest.mark.parametrize(
    "text, amount",
    [("$29.99", "29.99"), ("Item total: $39.98", "39.98"), ("Total: $1,299.00", "1299.00")],
)
def test_parse_amount(text, amount):
    assert parse_amount(text) == Decimal(amount)


def test_text_without_an_amount_raises():
    with pytest.raises(ValueError, match="No dollar amount"):
        parse_amount("Free")
