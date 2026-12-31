from __future__ import annotations

import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

from conformance.tooling import python_adapter
from conformance.tooling.loader import CorpusValidationError, load_records
from conformance.tooling.python_adapter import assert_conformant, decode_value, execute

ROOT = Path(__file__).resolve().parents[1]


def test_decode_value_preserves_exact_numeric_types() -> None:
    assert decode_value({"input_kind": "integer", "input": "-12"}) == -12
    decimal = decode_value({"input_kind": "decimal", "input": "1.00"})
    assert decimal == Decimal("1.00")
    assert decimal.as_tuple().exponent == -2
    digits = decode_value({"input_kind": "digits", "input": "001"})
    assert digits.digits == "001"
    fraction = decode_value({"input_kind": "fraction", "input": "2/4"})
    assert (fraction.numerator, fraction.denominator) == (2, 4)


def test_numeral_adapter_passes_only_explicit_api_options(monkeypatch) -> None:
    calls = {}

    def fake_render(value, **kwargs):
        calls["value"] = value
        calls["kwargs"] = kwargs
        return "captured"

    monkeypatch.setattr(python_adapter, "render", fake_render)
    record = {
        "operation": "numeral",
        "input_kind": "integer",
        "input": "1",
        "locale": "de",
        "form": "cardinal",
        "syntax": "attributive",
        "gender": "feminine",
        "case": "nominative",
        "features": {"dialect": ["north", "west"], "switch": True},
        "id": "de-one-feminine-nominative",
        "outputs": ["eine"],
        "note": "metadata is not an API option",
    }
    assert execute(record) == "captured"
    assert calls == {
        "value": 1,
        "kwargs": {
            "locale": "de",
            "form": "cardinal",
            "syntax": "attributive",
            "gender": "feminine",
            "case": "nominative",
            "features": {"dialect": ("north", "west"), "switch": True},
        },
    }


def test_currency_adapter_passes_only_supported_currency_options(monkeypatch) -> None:
    calls = {}

    def fake_currency(value, **kwargs):
        calls["value"] = value
        calls["kwargs"] = kwargs
        return "captured currency"

    monkeypatch.setattr(python_adapter, "render_currency", fake_currency)
    record = {
        "operation": "currency",
        "input_kind": "decimal",
        "input": "1.00",
        "locale": "en-US",
        "currency": "USD",
        "cents": False,
        "separator": " and ",
        "omit_zero_minor": True,
        "id": "currency-example",
        "outputs": ["captured currency"],
        "note": "not forwarded",
    }
    assert execute(record) == "captured currency"
    assert calls == {
        "value": Decimal("1.00"),
        "kwargs": {
            "locale": "en-US",
            "currency": "USD",
            "cents": False,
            "separator": " and ",
            "omit_zero_minor": True,
        },
    }


def test_alternatives_are_exact_and_diagnostics_show_id_expected_and_actual() -> None:
    record = {"id": "sample-case", "outputs": ("one", "a single unit")}
    assert_conformant(record, "a single unit")
    with pytest.raises(AssertionError, match="sample-case") as error:
        assert_conformant(record, "one ")
    assert "expected alternatives ['one', 'a single unit']" in str(error.value)
    assert "actual 'one '" in str(error.value)


def test_loader_defaults_to_stable_and_development_is_explicit() -> None:
    stable = load_records()
    all_cases = load_records(include_development=True)
    german = load_records(locales={"de"}, include_development=True)
    assert len(stable) == 257
    assert {record.status for record in stable} == {"stable"}
    assert len(all_cases) == 269
    assert len(german) == 12
    with pytest.raises(CorpusValidationError, match="no executable"):
        load_records(locales={"de"})


def test_empty_pytest_selection_is_a_collection_error() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "tests/test_conformance.py",
            "--conformance-locale",
            "zz",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "no cases selected" in result.stdout + result.stderr
