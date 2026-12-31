from __future__ import annotations

from conformance.tooling.python_adapter import assert_conformant, execute


def test_conformance_case(conformance_case) -> None:
    record = conformance_case
    actual = execute(record.values)
    assert_conformant(
        {"id": record.id, "source": record.source, **record.values}, actual
    )
