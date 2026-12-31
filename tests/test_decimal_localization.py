from __future__ import annotations

from decimal import Decimal

from numeralform import render


def test_german_canonical_decimal_fallback_keeps_existing_spelling() -> None:
    assert (
        render(Decimal("1.20"), locale="de", form="decimal") == "eins Komma zwei null"
    )


def test_canonical_decimal_keeps_visible_trailing_zero() -> None:
    assert render(Decimal("12.50"), locale="it", form="decimal").endswith("cinque zero")


def test_german_decimal_sign_is_independent_of_integer_magnitude() -> None:
    assert (
        render(Decimal("-0.10"), locale="de", form="decimal")
        == "minus null Komma eins null"
    )
