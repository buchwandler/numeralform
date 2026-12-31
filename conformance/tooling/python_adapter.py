"""Python execution adapter for portable conformance records."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from numeralform import DigitSequence, FractionNumber, render, render_currency


def decode_value(
    record: Mapping[str, Any],
) -> int | Decimal | DigitSequence | FractionNumber:
    kind = record["input_kind"]
    raw = record["input"]
    if kind == "integer":
        return int(raw)
    if kind == "decimal":
        return Decimal(raw)
    if kind == "digits":
        return DigitSequence(raw)
    if kind == "fraction":
        numerator, denominator = raw.split("/", 1)
        return FractionNumber(int(numerator), int(denominator))
    raise AssertionError(f"unvalidated input kind: {kind!r}")


def execute(record: Mapping[str, Any]) -> str:
    value = decode_value(record)
    if record["operation"] == "currency":
        kwargs = {"locale": record["locale"], "currency": record["currency"]}
        for key in ("cents", "separator", "omit_zero_minor"):
            if key in record:
                kwargs[key] = record[key]
        return render_currency(value, **kwargs)

    kwargs = {
        key: record[key]
        for key in (
            "locale",
            "form",
            "syntax",
            "gender",
            "case",
            "animacy",
            "grammatical_number",
            "noun_class",
            "definiteness",
            "state",
            "style",
        )
        if key in record
    }
    if "features" in record:
        features = record["features"]
        kwargs["features"] = {
            name: tuple(value) if isinstance(value, (list, tuple)) else value
            for name, value in features.items()
        }
    return render(value, **kwargs)


def assert_conformant(record: Mapping[str, Any], actual: str) -> None:
    outputs = record["outputs"]
    if actual not in outputs:
        raise AssertionError(
            f"{record['id']} ({record.get('source', '<corpus>')}): "
            f"actual {actual!r} is not one of expected alternatives {list(outputs)!r}"
        )
