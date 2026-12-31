from __future__ import annotations

import pytest

from numeralform import (
    Case,
    Gender,
    Morphology,
    NumeralForm,
    NumeralRequest,
    Syntax,
    capabilities,
    realize,
    render,
    supports,
)
from numeralform.errors import InvalidValueError, UnsupportedMorphologyError


@pytest.mark.parametrize(
    ("gender", "case", "expected"),
    [
        (Gender.MASCULINE, Case.NOMINATIVE, "ein"),
        (Gender.FEMININE, Case.NOMINATIVE, "eine"),
        (Gender.NEUTER, Case.NOMINATIVE, "ein"),
        (Gender.MASCULINE, Case.ACCUSATIVE, "einen"),
        (Gender.FEMININE, Case.ACCUSATIVE, "eine"),
        (Gender.NEUTER, Case.ACCUSATIVE, "ein"),
        (Gender.MASCULINE, Case.DATIVE, "einem"),
        (Gender.FEMININE, Case.DATIVE, "einer"),
        (Gender.NEUTER, Case.DATIVE, "einem"),
        (Gender.MASCULINE, Case.GENITIVE, "eines"),
        (Gender.FEMININE, Case.GENITIVE, "einer"),
        (Gender.NEUTER, Case.GENITIVE, "eines"),
    ],
)
def test_attributive_one_agrees_with_gender_and_case(
    gender: Gender, case: Case, expected: str
) -> None:
    result = realize(
        1,
        locale="de",
        syntax=Syntax.ATTRIBUTIVE,
        gender=gender,
        case=case,
    )

    assert result.text == expected
    assert result.locale == "de"
    assert result.requested_locale == "de"
    assert result.form is NumeralForm.CARDINAL
    assert result.syntax is Syntax.ATTRIBUTIVE
    assert result.morphology.gender is gender
    assert result.morphology.case is case


def test_structured_and_keyword_api_render_attributive_one() -> None:
    request = NumeralRequest(
        value=1,
        locale="de",
        form=NumeralForm.CARDINAL,
        syntax=Syntax.ATTRIBUTIVE,
        morphology=Morphology(gender=Gender.FEMININE, case=Case.NOMINATIVE),
    )

    assert realize(request).text == "eine"
    assert (
        render(
            1,
            locale="de",
            syntax=Syntax.ATTRIBUTIVE,
            gender=Gender.MASCULINE,
            case=Case.NOMINATIVE,
        )
        == "ein"
    )
    assert (
        f"{render(1, locale='de', syntax='attributive', gender='feminine', case='nominative')} Frau "
        f"und {render(1, locale='de', syntax='attributive', gender='masculine', case='nominative')} Mann"
        == "eine Frau und ein Mann"
    )


def test_attributive_one_capabilities_are_explicit_and_bounded() -> None:
    profile = next(
        profile
        for profile in capabilities("de").profiles
        if profile.form is NumeralForm.CARDINAL
        and Syntax.ATTRIBUTIVE in profile.syntaxes
    )

    assert profile.genders == frozenset(
        {Gender.MASCULINE, Gender.FEMININE, Gender.NEUTER}
    )
    assert profile.cases == frozenset(
        {Case.NOMINATIVE, Case.ACCUSATIVE, Case.DATIVE, Case.GENITIVE}
    )
    assert profile.domain.minimum == 1
    assert profile.domain.maximum == 1
    assert not profile.domain.allow_negative


@pytest.mark.parametrize(
    ("gender", "case"),
    [
        (gender, case)
        for gender in (Gender.MASCULINE, Gender.FEMININE, Gender.NEUTER)
        for case in (Case.NOMINATIVE, Case.ACCUSATIVE, Case.DATIVE, Case.GENITIVE)
    ],
)
def test_supports_checks_each_attributive_one_cell(gender: Gender, case: Case) -> None:
    assert supports(
        "de",
        syntax=Syntax.ATTRIBUTIVE,
        morphology={"gender": gender, "case": case},
        value=1,
    )

    assert supports(
        "de",
        syntax=Syntax.ATTRIBUTIVE,
        morphology={"gender": gender, "case": case},
    )


def test_attributive_one_rejects_missing_or_unsupported_morphology() -> None:
    with pytest.raises(UnsupportedMorphologyError):
        render(1, locale="de", syntax=Syntax.ATTRIBUTIVE)
    with pytest.raises(UnsupportedMorphologyError):
        render(
            1,
            locale="de",
            syntax=Syntax.ATTRIBUTIVE,
            gender=Gender.MASCULINE,
        )
    with pytest.raises(UnsupportedMorphologyError):
        render(
            1,
            locale="de",
            syntax=Syntax.ATTRIBUTIVE,
            case=Case.NOMINATIVE,
        )
    with pytest.raises(UnsupportedMorphologyError):
        render(
            1,
            locale="de",
            gender=Gender.MASCULINE,
            case=Case.NOMINATIVE,
        )
    with pytest.raises(UnsupportedMorphologyError):
        render(
            1,
            locale="de",
            syntax=Syntax.ATTRIBUTIVE,
            gender=Gender.COMMON,
            case=Case.NOMINATIVE,
        )
    with pytest.raises(UnsupportedMorphologyError):
        render(
            1,
            locale="de",
            syntax=Syntax.ATTRIBUTIVE,
            gender=Gender.MASCULINE,
            case=Case.INSTRUMENTAL,
        )

    assert not supports("de", syntax=Syntax.ATTRIBUTIVE, value=1)

    assert not supports("de", syntax=Syntax.ATTRIBUTIVE)
    assert not supports(
        "de",
        syntax=Syntax.ATTRIBUTIVE,
        morphology={"gender": Gender.MASCULINE},
        value=1,
    )
    assert not supports(
        "de",
        syntax=Syntax.ATTRIBUTIVE,
        morphology={"case": Case.NOMINATIVE},
        value=1,
    )
    assert not supports(
        "de",
        syntax=Syntax.ATTRIBUTIVE,
        morphology={"gender": Gender.COMMON, "case": Case.NOMINATIVE},
        value=1,
    )

    assert not supports(
        "de",
        syntax=Syntax.ATTRIBUTIVE,
        morphology={"gender": Gender.MASCULINE, "case": Case.INSTRUMENTAL},
        value=1,
    )
    assert not supports(
        "de",
        syntax=Syntax.ATTRIBUTIVE,
        morphology={"gender": Gender.MASCULINE, "case": Case.NOMINATIVE},
        value=2,
    )
    assert not supports(
        "de",
        morphology={"gender": Gender.MASCULINE, "case": Case.NOMINATIVE},
        value=1,
    )


@pytest.mark.parametrize("value", [0, 2, -1])
def test_attributive_one_rejects_values_outside_its_domain(value: int) -> None:
    with pytest.raises(InvalidValueError):
        render(
            value,
            locale="de",
            syntax=Syntax.ATTRIBUTIVE,
            gender=Gender.FEMININE,
            case=Case.NOMINATIVE,
        )


def test_standalone_cardinal_and_ordinal_behavior_is_unchanged() -> None:
    assert render(1, locale="de") == "eins"
    assert render(1, locale="de", form=NumeralForm.ORDINAL) == "erste"
