"""German numeral renderer."""

from __future__ import annotations

from ..errors import InvalidValueError, UnsupportedMorphologyError
from ..locale import CapabilityProfile, LocaleCapabilities, NumericDomain
from ..model import Case, Gender, NumeralForm, NumeralRequest, NumeralResult, Syntax
from .base import require_int, validate_request

_UNITS = (
    "null",
    "ein",
    "zwei",
    "drei",
    "vier",
    "fünf",
    "sechs",
    "sieben",
    "acht",
    "neun",
)
_TEENS = (
    "zehn",
    "elf",
    "zwölf",
    "dreizehn",
    "vierzehn",
    "fünfzehn",
    "sechzehn",
    "siebzehn",
    "achtzehn",
    "neunzehn",
)
_TENS = (
    "",
    "",
    "zwanzig",
    "dreißig",
    "vierzig",
    "fünfzig",
    "sechzig",
    "siebzig",
    "achtzig",
    "neunzig",
)
_ORDINALS = {
    0: "nullte",
    1: "erste",
    2: "zweite",
    3: "dritte",
    4: "vierte",
    5: "fünfte",
    6: "sechste",
    7: "siebte",
    8: "achte",
    9: "neunte",
    10: "zehnte",
    11: "elfte",
    12: "zwölfte",
    13: "dreizehnte",
    14: "vierzehnte",
    15: "fünfzehnte",
    16: "sechzehnte",
    17: "siebzehnte",
    18: "achtzehnte",
    19: "neunzehnte",
}


_ATTRIBUTIVE_ONE = {
    (Gender.MASCULINE, Case.NOMINATIVE): "ein",
    (Gender.FEMININE, Case.NOMINATIVE): "eine",
    (Gender.NEUTER, Case.NOMINATIVE): "ein",
    (Gender.MASCULINE, Case.ACCUSATIVE): "einen",
    (Gender.FEMININE, Case.ACCUSATIVE): "eine",
    (Gender.NEUTER, Case.ACCUSATIVE): "ein",
    (Gender.MASCULINE, Case.DATIVE): "einem",
    (Gender.FEMININE, Case.DATIVE): "einer",
    (Gender.NEUTER, Case.DATIVE): "einem",
    (Gender.MASCULINE, Case.GENITIVE): "eines",
    (Gender.FEMININE, Case.GENITIVE): "einer",
    (Gender.NEUTER, Case.GENITIVE): "eines",
}
_SCALES = [
    (1_000_000_000_000, "Billion", "Billionen"),
    (1_000_000_000, "Milliarde", "Milliarden"),
    (1_000_000, "Million", "Millionen"),
    (1_000, "tausend", "tausend"),
    (100, "hundert", "hundert"),
]
_MAX_CARDINAL = 999_999_999_999_999
_MAX_ORDINAL = _MAX_CARDINAL
_MAX_GENDERED_ORDINAL = 999_999


class GermanRenderer:
    locale = "de"

    @staticmethod
    def capabilities() -> LocaleCapabilities:
        return LocaleCapabilities(
            profiles=(
                CapabilityProfile(
                    NumeralForm.CARDINAL,
                    domain=NumericDomain(maximum=_MAX_CARDINAL),
                ),
                CapabilityProfile(
                    NumeralForm.CARDINAL,
                    syntaxes=frozenset({Syntax.ATTRIBUTIVE}),
                    genders=frozenset(
                        {Gender.MASCULINE, Gender.FEMININE, Gender.NEUTER}
                    ),
                    cases=frozenset(
                        {
                            Case.NOMINATIVE,
                            Case.ACCUSATIVE,
                            Case.DATIVE,
                            Case.GENITIVE,
                        }
                    ),
                    domain=NumericDomain(minimum=1, maximum=1, allow_negative=False),
                ),
                CapabilityProfile(
                    NumeralForm.ORDINAL,
                    syntaxes=frozenset({Syntax.STANDALONE, Syntax.ORDINAL_ADJECTIVAL}),
                    domain=NumericDomain(
                        minimum=0, maximum=_MAX_ORDINAL, allow_negative=False
                    ),
                ),
                CapabilityProfile(
                    NumeralForm.ORDINAL,
                    syntaxes=frozenset({Syntax.STANDALONE, Syntax.ORDINAL_ADJECTIVAL}),
                    genders=frozenset(
                        {
                            Gender.MASCULINE,
                            Gender.FEMININE,
                            Gender.NEUTER,
                        }
                    ),
                    domain=NumericDomain(
                        minimum=0,
                        maximum=_MAX_GENDERED_ORDINAL,
                        allow_negative=False,
                    ),
                ),
                CapabilityProfile(NumeralForm.DIGITS),
                CapabilityProfile(NumeralForm.YEAR),
            ),
            notes=(
                "German uses unit/tens inversion (einundzwanzig).",
                "Scale words capitalize (Million, Milliarde).",
            ),
        )

    def render(self, request: NumeralRequest) -> NumeralResult:
        validate_request(request, self.capabilities())
        value = request.value
        if request.form is NumeralForm.DIGITS:
            text = self._digits(value)
        elif request.form is NumeralForm.ORDINAL:
            text = self._agree_ordinal(
                self._ordinal(require_int(value)), request.morphology.gender
            )
        elif request.form is NumeralForm.YEAR:
            text = self._year(require_int(value))
        elif (
            request.form is NumeralForm.CARDINAL
            and request.syntax is Syntax.ATTRIBUTIVE
        ):
            text = self._attributive_one(request)
        else:
            text = self._cardinal(require_int(value))
        return NumeralResult(
            text, request.locale, request.form, request.style, request.morphology
        )

    @staticmethod
    def _attributive_one(request: NumeralRequest) -> str:
        gender = request.morphology.gender
        case = request.morphology.case
        if gender is None or case is None:
            raise UnsupportedMorphologyError(
                "German attributive cardinal one requires both gender and case"
            )
        return _ATTRIBUTIVE_ONE[(Gender.coerce(gender), Case.coerce(case))]

    def _cardinal(self, value: int) -> str:
        if not isinstance(value, int) or isinstance(value, bool):
            raise InvalidValueError("cardinal form requires an integer")
        if abs(value) > _MAX_CARDINAL:
            raise InvalidValueError(
                "German cardinal supports integers up to 999999999999999"
            )
        if value < 0:
            return "minus " + self._cardinal(-value)
        if value == 0:
            return "null"
        if value < 10:
            return _UNITS[value] if value > 1 else "eins"
        if value < 20:
            return _TEENS[value - 10]
        if value < 100:
            tens, units = divmod(value, 10)
            return _TENS[tens] if units == 0 else f"{_UNITS[units]}und{_TENS[tens]}"
        if value < 1_000:
            hundreds, remainder = divmod(value, 100)
            prefix = ("ein" if hundreds == 1 else _UNITS[hundreds]) + "hundert"
            return prefix + (self._cardinal(remainder) if remainder else "")
        for scale, singular, plural in _SCALES:
            if value >= scale:
                quotient, remainder = divmod(value, scale)
                if scale >= 1_000_000:
                    prefix = (
                        f"eine {singular}"
                        if quotient == 1
                        else f"{self._cardinal(quotient)} {plural}"
                    )
                    return prefix + (
                        f" {self._cardinal(remainder)}" if remainder else ""
                    )
                if scale == 1_000:
                    prefix = (
                        "eintausend"
                        if quotient == 1
                        else f"{self._cardinal(quotient)}tausend"
                    )
                    return prefix + (self._cardinal(remainder) if remainder else "")
        raise InvalidValueError("German cardinal value is outside the supported range")

    def _year(self, value: int) -> str:
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise InvalidValueError("year form requires a non-negative integer")
        if 1100 <= value < 2000:
            century, remainder = divmod(value, 100)
            prefix = f"{self._cardinal(century)}hundert"
            return prefix + (self._cardinal(remainder) if remainder else "")
        return self._cardinal(value)

    @staticmethod
    def _agree_ordinal(text: str, gender: Gender | None) -> str:
        if gender is None or gender is Gender.FEMININE:
            return text
        if not text.endswith("e"):
            raise InvalidValueError("German ordinal agreement requires an -e base form")
        ending = "er" if gender is Gender.MASCULINE else "es"
        return text[:-1] + ending

    def _ordinal(self, value: int) -> str:
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise InvalidValueError("ordinal form requires a non-negative integer")
        if value in _ORDINALS:
            return _ORDINALS[value]
        if value < 100:
            tens, units = divmod(value, 10)
            if units:
                cardinal = self._cardinal(value)
                tens_word = _TENS[tens]
                return cardinal.removesuffix(tens_word) + tens_word + "ste"
            cardinal = self._cardinal(value)
            return cardinal + ("te" if value < 20 else "ste")
        for scale, name, _plural in _SCALES:
            if value >= scale:
                _quotient, remainder = divmod(value, scale)
                if remainder:
                    return self._cardinal(value - remainder) + self._ordinal(remainder)
                cardinal = self._cardinal(value)
                return cardinal + "ste"
        raise InvalidValueError("German ordinal is outside the supported range")

    def _digits(self, value) -> str:
        from ..model import DigitSequence

        if isinstance(value, DigitSequence):
            digits = value.digits
        elif isinstance(value, int) and not isinstance(value, bool):
            digits = str(abs(value))
        else:
            raise InvalidValueError("digits form requires an integer or DigitSequence")
        digit_words = (
            "null",
            "eins",
            "zwei",
            "drei",
            "vier",
            "fünf",
            "sechs",
            "sieben",
            "acht",
            "neun",
        )
        return " ".join(digit_words[int(d)] for d in digits)


__all__ = ["GermanRenderer"]
