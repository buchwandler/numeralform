"""Load normalized corpus records for execution."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from .validate import ROOT, CaseRecord, ValidationReport, validate_corpus


class CorpusValidationError(ValueError):
    """Raised when execution is attempted with an invalid corpus."""


def load_records(
    root: Path = ROOT,
    *,
    locales: Iterable[str] | None = None,
    include_development: bool = False,
) -> tuple[CaseRecord, ...]:
    selected_locales = set(locales) if locales is not None else None
    report: ValidationReport = validate_corpus(root, selected_locales)
    if report.errors:
        raise CorpusValidationError("\n".join(report.errors))
    statuses = {"stable", "development"} if include_development else {"stable"}
    records = tuple(record for record in report.records if record.status in statuses)
    if not records:
        selection = ", ".join(sorted(selected_locales or ())) or "stable corpus"
        raise CorpusValidationError(
            f"no executable conformance cases selected for {selection}"
        )
    return records
