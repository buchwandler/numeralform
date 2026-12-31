from __future__ import annotations

from decimal import Decimal
from fractions import Fraction

import pytest

from numeralform import (
    Case,
    DecimalNumber,
    DigitSequence,
    FractionNumber,
    Gender,
    Morphology,
    NumeralForm,
    NumeralRequest,
    Syntax,
    UnsupportedMorphologyError,
    canonicalize_locale,
    capabilities,
    fallback_chain,
    locales,
    realize,
    render,
    resolve_locale,
    supports,
)


def test_exports_and_request_result():
    request = NumeralRequest(
        21,
        "es-MX",
        syntax=Syntax.ATTRIBUTIVE,
        morphology=Morphology(gender=Gender.MASCULINE),
    )
    result = realize(request)
    assert result.text == "veintiún"
    assert result.locale == "es-MX"
    assert result.requested_locale == "es-MX"
    assert result.form == NumeralForm.CARDINAL


def test_primitive_convenience_inputs():
    assert render(Decimal("1.20"), locale="en") == "one point two zero"
    assert render(Fraction(1, 2), locale="en") == "one half"


def test_locale_normalization_and_fallback():
    assert canonicalize_locale("EN_us") == "en-US"
    assert canonicalize_locale("cn") == "zh-CN"
    assert fallback_chain("en-US") == ("en-US", "en")
    assert resolve_locale("en-US") == "en-US"
    assert resolve_locale("en-GB") == "en-GB"
    assert "en" in locales()
    assert "en-US" in locales()
    assert "en-GB" in locales()
    assert "ru" in locales()
    assert "am" in locales()
    assert "kk" in locales()


def test_capabilities_are_truthful():
    assert NumeralForm.ORDINAL in capabilities("ru").forms
    assert Gender.FEMININE in capabilities("ru").genders
    assert Case.GENITIVE in capabilities("ru").cases


def test_unsupported_morphology_is_strict():
    with pytest.raises(UnsupportedMorphologyError):
        render(2, locale="en", case="genitive")
    with pytest.raises(UnsupportedMorphologyError):
        render(2, locale="es", gender="neuter")


def test_supported_profiles_render_representative_values():
    sample_values = {
        NumeralForm.CARDINAL: (0, 1, 2, 10, 21, 42, 100, 1000),
        NumeralForm.ORDINAL: (1, 2, 10, 21, 42),
        NumeralForm.ORDINAL_NUMERIC: (1, 2, 10, 42),
        NumeralForm.YEAR: (1, 42, 2024),
        NumeralForm.DECIMAL: (DecimalNumber("12", "50"),),
        NumeralForm.FRACTION: (FractionNumber(2, 3),),
        NumeralForm.DIGITS: (DigitSequence("0042"),),
    }
    for locale in locales():
        for profile in capabilities(locale).profiles:
            for syntax in profile.syntaxes:
                for style in profile.styles:
                    for value in sample_values.get(profile.form, (42,)):
                        if supports(
                            locale,
                            form=profile.form,
                            syntax=syntax,
                            style=style,
                            value=value,
                        ):
                            assert render(
                                value,
                                locale=locale,
                                form=profile.form,
                                syntax=syntax,
                                style=style,
                            )


def test_cardinal_renderers_cover_common_numeric_paths():
    for locale in locales():
        values = range(90)
        if not locale.startswith("pt"):
            values = (*values, 99, 100, 101, 110, 999, 1000, 1001, 2024)
        for value in values:
            assert render(value, locale=locale)
