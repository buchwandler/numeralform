from __future__ import annotations

import unicodedata

import pytest

from numeralform import DecimalNumber, DigitSequence, render, supports

FOUNDATION_LOCALES = (
    "bg",
    "el",
    "et",
    "eu",
    "ka",
    "ku",
    "lb",
    "ml",
    "mr",
    "ne",
    "sq",
    "sw",
    "ur",
)


@pytest.mark.parametrize("locale", FOUNDATION_LOCALES)
def test_foundation_numeric_contract(locale: str) -> None:
    for value in (0, 42, 89, 99, 100, 101, 110, 999, 1000, 1001, 2024):
        assert render(value, locale=locale)
    assert render(DigitSequence("0010"), locale=locale, form="digits")
    assert render(DecimalNumber("1", "20"), locale=locale)
    assert supports(locale, form="cardinal", value=9_999)
    assert not supports(locale, form="cardinal", value=10_000)


@pytest.mark.parametrize("locale", FOUNDATION_LOCALES)
def test_new_outputs_are_nfc(locale: str) -> None:
    assert unicodedata.normalize("NFC", render(42, locale=locale)) == render(
        42, locale=locale
    )
