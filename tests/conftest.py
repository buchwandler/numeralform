from __future__ import annotations

import pytest

from conformance.tooling.loader import CorpusValidationError, load_records


def pytest_addoption(parser) -> None:
    group = parser.getgroup("conformance")
    group.addoption(
        "--conformance-development",
        action="store_true",
        help="include development-status conformance cases",
    )
    group.addoption(
        "--conformance-locale",
        action="append",
        default=None,
        metavar="LOCALE",
        help="select a locale family or exact locale tag; may be repeated",
    )


def pytest_generate_tests(metafunc) -> None:
    if "conformance_case" not in metafunc.fixturenames:
        return
    config = metafunc.config
    try:
        records = load_records(
            locales=config.getoption("--conformance-locale"),
            include_development=config.getoption("--conformance-development"),
        )
    except CorpusValidationError as exc:
        raise pytest.UsageError(str(exc)) from exc
    metafunc.parametrize(
        "conformance_case", records, ids=[record.id for record in records]
    )


@pytest.fixture(scope="session")
def conformance_expected_outputs() -> dict[str, tuple[str, ...]]:
    try:
        records = load_records(include_development=True)
    except CorpusValidationError as exc:
        raise pytest.UsageError(str(exc)) from exc
    return {
        record.id: tuple(record.values["outputs"])
        for record in records
        if "outputs" in record.values
    }
