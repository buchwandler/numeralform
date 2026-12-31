from __future__ import annotations

from decimal import Decimal
from fractions import Fraction

import pytest

from numeralform import (
    DigitSequence,
    NumeralForm,
    capabilities,
    locales,
    render,
    supports,
)
from numeralform.errors import NumeralFormError


@pytest.mark.parametrize("locale", locales())
def test_supported_locales_have_executable_profiles(locale):
    samples = {
        NumeralForm.DECIMAL: Decimal(0),
        NumeralForm.FRACTION: Fraction(0, 1),
        NumeralForm.DIGITS: DigitSequence("0"),
    }
    caps = capabilities(locale)
    assert caps.forms
    for profile in caps.profiles:
        value = samples.get(profile.form, 0)
        minimum = profile.domain.minimum or 0
        if isinstance(value, int) and value < minimum:
            value = minimum
        syntax = next(iter(profile.syntaxes))
        morphology = {}
        if profile.genders:
            morphology["gender"] = next(iter(profile.genders))
        if profile.cases:
            morphology["case"] = next(iter(profile.cases))
        assert supports(
            locale,
            form=profile.form,
            syntax=syntax,
            value=value,
            morphology=morphology,
        )


def test_spokenform_base_inventory_is_canonical():
    expected = {
        "am",
        "ar",
        "az",
        "be",
        "bn",
        "ca",
        "ce",
        "cs",
        "cy",
        "da",
        "de",
        "en",
        "eo",
        "es",
        "fa",
        "fi",
        "fr",
        "he",
        "hi",
        "hu",
        "hy",
        "id",
        "is",
        "it",
        "ja",
        "kk",
        "kn",
        "ko",
        "lt",
        "lv",
        "mn",
        "nl",
        "no",
        "pl",
        "pt",
        "ro",
        "ru",
        "sk",
        "sl",
        "sr",
        "sv",
        "te",
        "tet",
        "tg",
        "th",
        "tr",
        "uk",
        "vi",
        "zh",
    }
    assert expected <= set(locales())
    assert "kz" not in locales()


def test_domains_agree_with_renderer_boundaries():
    assert supports("en", value=999_999_999_999)
    assert not supports("en", value=1_000_000_000_000)
    assert supports("es", form="ordinal", value=999_999_999)
    assert not supports("es", form="ordinal", value=1_000_000_000)
    assert supports("fi", value=9_999)
    assert supports("fi", value=1_000_000)


@pytest.mark.parametrize("gender", ["masculine", "feminine", "neuter"])
def test_german_gendered_ordinal_reviewed_domain(gender):
    morphology = {"gender": gender}
    assert supports("de", form="ordinal", morphology=morphology, value=0)
    assert supports("de", form="ordinal", morphology=morphology, value=999_999)
    assert not supports("de", form="ordinal", morphology=morphology, value=1_000_000)


def test_german_ordinal_does_not_overadvertise_morphology():
    assert supports("de", form="ordinal", value=1_000_000)
    assert not supports("de", form="ordinal", morphology={"gender": "common"}, value=2)
    assert not supports("de", form="ordinal", morphology={"case": "dative"}, value=2)
    assert not supports(
        "de", form="ordinal_num", morphology={"gender": "masculine"}, value=2
    )
    assert not supports(
        "de", form="cardinal", morphology={"gender": "masculine"}, value=2
    )


def test_finnish_reviewed_domain_boundaries():
    maximum = 999_999_999_999
    for form in (
        NumeralForm.CARDINAL,
        NumeralForm.ORDINAL,
        NumeralForm.ORDINAL_NUMERIC,
    ):
        assert supports("fi", form=form, value=maximum)
        assert not supports("fi", form=form, value=maximum + 1)
        assert render(maximum, locale="fi", form=form)


def test_unsupported_rendering_is_an_explicit_error():
    with pytest.raises(NumeralFormError):
        render(1, locale="xx")
