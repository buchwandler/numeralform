from __future__ import annotations

import subprocess
import sys
import textwrap
from decimal import Decimal

import pytest

from numeralform import (
    DigitSequence,
    NumeralFormError,
    render,
    render_currency,
    supports_currency,
)
from numeralform.errors import InvalidValueError, UnsupportedMorphologyError


def test_spanish_digit_gender_is_rejected():
    with pytest.raises(UnsupportedMorphologyError):
        render(DigitSequence("12"), locale="es", gender="feminine")


def test_spanish_digit_attributive_syntax_is_rejected():
    with pytest.raises(UnsupportedMorphologyError):
        render(DigitSequence("12"), locale="es", syntax="attributive")


def test_russian_digit_gender_is_rejected():
    with pytest.raises(UnsupportedMorphologyError):
        render(DigitSequence("12"), locale="ru", gender="feminine")


def test_russian_decimal_gender_is_rejected():
    from numeralform import DecimalNumber

    with pytest.raises(UnsupportedMorphologyError):
        render(DecimalNumber("1", "2"), locale="ru", gender="feminine")


def test_english_digit_style_is_rejected():
    with pytest.raises(NumeralFormError):
        render(DigitSequence("12"), locale="en", style="british-and")


def test_spanish_ordinal_above_domain_is_package_error():
    with pytest.raises(NumeralFormError):
        render(1_000_000_000, locale="es", form="ordinal")


def test_locale_owned_numeric_ordinals_match_capabilities():
    from numeralform import capabilities, supports
    from numeralform.model import NumeralForm

    assert NumeralForm.ORDINAL_NUMERIC in capabilities("en").forms
    assert supports("es", form="ordinal_num", value=5)


def test_finnish_rejects_unsupported_case():
    with pytest.raises(UnsupportedMorphologyError):
        render(1, locale="fi", case="genitive")


def test_english_scale_overflow_is_rejected():
    with pytest.raises(InvalidValueError):
        render(10**12, locale="en")


def test_custom_registration_does_not_suppress_builtins():
    script = textwrap.dedent(
        """
        from numeralform import locales, render
        from numeralform.registry import register_locale

        class CustomRenderer:
            locale = "xx"

            @staticmethod
            def capabilities():
                from numeralform.locale import LocaleCapabilities
                from numeralform.model import NumeralForm
                return LocaleCapabilities(forms={NumeralForm.CARDINAL})

            @staticmethod
            def render(request):
                from numeralform.model import NumeralResult
                return NumeralResult("custom", request.locale, request.form, request.style, request.morphology)

        register_locale("xx", CustomRenderer)
        assert "xx" in locales()
        assert "en" in locales()
        assert render(1, locale="xx") == "custom"
        """
    )
    completed = subprocess.run(
        [sys.executable, "-c", script], check=True, capture_output=True, text=True
    )
    assert completed.stdout == ""


def test_registration_and_executable_support_are_distinct():
    from numeralform import is_registered, supports
    from numeralform.model import NumeralForm

    assert is_registered("ar")
    assert supports("ar", form=NumeralForm.CARDINAL, value=42)
    assert supports("en")
    assert supports("en", form=NumeralForm.CARDINAL, value=42)
    assert supports("en", form=NumeralForm.ORDINAL_NUMERIC)


def test_profile_details_are_deterministic():
    completed = subprocess.run(
        [sys.executable, "-m", "numeralform.cli", "--capabilities", "es"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert '"profiles"' in completed.stdout
    assert completed.stdout.index('"form": "cardinal"') < completed.stdout.index(
        '"form": "decimal"'
    )


def test_supported_num2words_mappings():
    from numeralform.compat import num2words

    assert num2words(42, lang="en") == "forty-two"
    assert num2words(42, lang="en", to="ordinal") == "forty-second"
    assert num2words(2024, lang="en", to="year") == "twenty twenty-four"


def test_unknown_legacy_options_fail():
    from numeralform.compat import num2words

    with pytest.raises(NumeralFormError):
        num2words(42, currency="EUR")


def test_currency_locale_morphology_and_joining():
    assert "центов" in render_currency(Decimal("0.38"), locale="ru", currency="EUR")
    assert "treinta y un céntimos" in render_currency(
        Decimal("0.31"), locale="es", currency="EUR"
    )
    assert "dva eura" in render_currency(Decimal("2.02"), locale="cs", currency="EUR")
    assert "centy" in render_currency(Decimal("2.02"), locale="cs", currency="EUR")
    assert "หนึ่งยูโร" in render_currency(Decimal("1.20"), locale="th", currency="EUR")
    assert " und " in render_currency(Decimal("1.20"), locale="de", currency="EUR")
    assert render_currency(Decimal("8938.50"), locale="de", currency="GBP").endswith(
        "Pfund und fünfzig Pence"
    )
    assert render_currency(Decimal("5532.49"), locale="de", currency="USD").endswith(
        "Dollar und neunundvierzig Cent"
    )
    assert " et " in render_currency(Decimal("1.20"), locale="fr", currency="EUR")


def test_german_gendered_ordinal_supports_existing_syntaxes():
    standalone = render(
        2, locale="de", form="ordinal", syntax="standalone", gender="masculine"
    )
    adjectival = render(
        2,
        locale="de",
        form="ordinal",
        syntax="ordinal-adjectival",
        gender="masculine",
    )
    assert standalone == adjectival


def test_german_gendered_ordinal_rejects_unsupported_dimensions():
    with pytest.raises(UnsupportedMorphologyError):
        render(2, locale="de", form="ordinal", gender="common")
    with pytest.raises(UnsupportedMorphologyError):
        render(2, locale="de", form="ordinal", case="dative")
    with pytest.raises(NumeralFormError):
        render(1_000_000, locale="de", form="ordinal", gender="masculine")
    with pytest.raises(UnsupportedMorphologyError):
        render(2, locale="de", form="ordinal_num", gender="masculine")
    with pytest.raises(UnsupportedMorphologyError):
        render(2, locale="de", gender="masculine")


def test_german_cardinal_scale_boundaries() -> None:
    assert render(999_999_999_999, locale="de")
    assert render(999_999_999_999_999, locale="de")
    with pytest.raises(InvalidValueError):
        render(1_000_000_000_000_000, locale="de")


def test_01_todo_runtime_examples():
    assert render_currency(Decimal("1.01"), locale="fi", currency="GBP").endswith(
        "yksi pennyä"
    )
    assert render_currency(Decimal("1.21"), locale="fi", currency="INR").endswith(
        "kaksikymmentäyksi paisaa"
    )
    assert render(653_000_000, locale="it").startswith("seicentocinquantatré milioni")
    assert "trémila" not in render(273_000, locale="it")
    assert render_currency(Decimal("0.61"), locale="it", currency="EUR").endswith(
        "sessantun centesimi"
    )
    assert "cêntimo" in render_currency(Decimal("1.01"), locale="pt", currency="AUD")
    assert "péni" in render_currency(Decimal("1.01"), locale="pt", currency="GBP")
    assert render(Decimal("722124.81"), locale="ru", form="decimal").endswith(
        "восемьдесят одна сотая"
    )


def test_localized_currency_support_and_morphology():
    assert supports_currency("es", "CAD")
    assert supports_currency("fi", "AUD")
    assert supports_currency("pt", "CAD")
    assert not supports_currency("fi", "CHF")
    assert "una libra" in render_currency(Decimal("1.00"), locale="es", currency="GBP")
    assert "one paisa" in render_currency(Decimal("1.01"), locale="en", currency="INR")


def test_audited_currency_sign_gender_regional_and_attachment_fixes():
    assert render_currency(Decimal("-1.00"), locale="fr", currency="EUR").startswith(
        "moins un euro"
    )
    assert "cêntimo" in render_currency(Decimal("2.01"), locale="pt-PT", currency="AUD")
    assert "péni" in render_currency(Decimal("1.01"), locale="pt-PT", currency="GBP")


def test_audited_locale_grammar_fixes():
    assert "trémila" not in render(273_000, locale="it")


@pytest.mark.parametrize(
    ("locale", "value", "suffix"),
    [("bn", 601, " সাল"), ("hy", 973, " թվական"), ("mn", 8857, " он")],
)
def test_locale_year_policies_have_explicit_suffixes(locale, value, suffix):
    assert render(value, locale=locale, form="year").endswith(suffix)
