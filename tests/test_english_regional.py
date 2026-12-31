from decimal import Decimal

from numeralform import render


def test_english_decimal_form_is_inferred_by_the_public_api():
    assert render(Decimal("1.20"), locale="en") == render(
        Decimal("1.20"), locale="en", form="decimal"
    )
