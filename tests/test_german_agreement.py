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
    ("gender", "case", "case_id"),
    [
        (Gender.MASCULINE, Case.NOMINATIVE, "de-one-masculine-nominative"),
        (Gender.FEMININE, Case.NOMINATIVE, "de-one-feminine-nominative"),
        (Gender.NEUTER, Case.NOMINATIVE, "de-one-neuter-nominative"),
        (Gender.MASCULINE, Case.ACCUSATIVE, "de-one-masculine-accusative"),
        (Gender.FEMININE, Case.ACCUSATIVE, "de-one-feminine-accusative"),
        (Gender.NEUTER, Case.ACCUSATIVE, "de-one-neuter-accusative"),
        (Gender.MASCULINE, Case.DATIVE, "de-one-masculine-dative"),
        (Gender.FEMININE, Case.DATIVE, "de-one-feminine-dative"),
        (Gender.NEUTER, Case.DATIVE, "de-one-neuter-dative"),
        (Gender.MASCULINE, Case.GENITIVE, "de-one-masculine-genitive"),
        (Gender.FEMININE, Case.GENITIVE, "de-one-feminine-genitive"),
        (Gender.NEUTER, Case.GENITIVE, "de-one-neuter-genitive"),
    ],
)
def test_attributive_one_agrees_with_gender_and_case(
    gender: Gender,
    case: Case,
    case_id: str,
    conformance_expected_outputs: dict[str, tuple[str, ...]],
) -> None:
    result = realize(
        1,
        locale="de",
        syntax=Syntax.ATTRIBUTIVE,
        gender=gender,
        case=case,
    )

    assert result.text == conformance_expected_outputs[case_id][0]
    assert result.locale == "de"
    assert result.requested_locale == "de"
    assert result.form is NumeralForm.CARDINAL
    assert result.syntax is Syntax.ATTRIBUTIVE
    assert result.morphology.gender is gender
    assert result.morphology.case is case


def test_structured_and_keyword_api_render_attributive_one(
    conformance_expected_outputs: dict[str, tuple[str, ...]],
) -> None:
    request = NumeralRequest(
        value=1,
        locale="de",
        form=NumeralForm.CARDINAL,
        syntax=Syntax.ATTRIBUTIVE,
        morphology=Morphology(gender=Gender.FEMININE, case=Case.NOMINATIVE),
    )
    outputs = conformance_expected_outputs

    assert realize(request).text == outputs["de-one-feminine-nominative"][0]
    masculine = render(
        1,
        locale="de",
        syntax=Syntax.ATTRIBUTIVE,
        gender=Gender.MASCULINE,
        case=Case.NOMINATIVE,
    )
    assert masculine == outputs["de-one-masculine-nominative"][0]
    feminine = render(
        1,
        locale="de",
        syntax="attributive",
        gender="feminine",
        case="nominative",
    )
    assert f"{feminine} Frau und {masculine} Mann" == (
        f"{outputs['de-one-feminine-nominative'][0]} Frau und "
        f"{outputs['de-one-masculine-nominative'][0]} Mann"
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


def test_standalone_cardinal_and_ordinal_behavior_is_unchanged(
    conformance_expected_outputs: dict[str, tuple[str, ...]],
) -> None:
    outputs = conformance_expected_outputs
    expected_ordinal = outputs["p2-de-ordinal-1-0b3cdb3503"][0]
    assert render(1, locale="de", form=NumeralForm.ORDINAL) == expected_ordinal
