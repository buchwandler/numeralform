from __future__ import annotations

from decimal import Decimal

from numeralform import render


def test_canonical_decimal_keeps_visible_trailing_zero() -> None:
    assert render(Decimal("12.50"), locale="it", form="decimal").endswith("cinque zero")
