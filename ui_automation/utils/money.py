"""Read money values from page text, e.g. "$29.99" or "Item total: $39.98"."""

import re
from decimal import Decimal

_AMOUNT = re.compile(r"\$\s*(\d[\d,]*(?:\.\d+)?)")


def parse_amount(text: str) -> Decimal:
    """Return the first dollar amount in ``text`` as a Decimal.

    Decimal (not float) keeps cents exact, so 29.99 + 9.99 == 39.98 holds.
    Thousands separators are accepted: "$1,299.00" is 1299.00.
    """
    match = _AMOUNT.search(text)
    if match is None:
        raise ValueError(f"No dollar amount found in {text!r}")
    return Decimal(match.group(1).replace(",", ""))
