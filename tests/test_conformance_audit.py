from __future__ import annotations

from conformance.tooling.audit_python_outputs import (
    ALLOWLIST,
    audit_test_tree,
    find_literal_output_assertions,
)


def test_audit_detects_direct_and_structured_output_literals() -> None:
    source = """
def test_literal_outputs():
    assert render(42, locale="en") == "forty-two"
    assert "one" == realize(1, locale="en").text
    assert render(42, locale="en") != "42"
    assert render(1, locale="en") == render(1, locale="en", form="cardinal")
"""

    findings = find_literal_output_assertions(source, path="tests/example.py")

    assert [finding.expected for finding in findings] == ["forty-two", "one"]


def test_audit_accepts_only_reviewed_language_neutral_allowlist_entries() -> None:
    assert len(ALLOWLIST) == 5
    assert all(reason for reason in ALLOWLIST.values())
    assert audit_test_tree() == ()
