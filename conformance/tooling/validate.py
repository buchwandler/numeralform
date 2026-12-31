"""Validate the portable conformance corpus without importing numeralform."""

from __future__ import annotations

import argparse
import json
import re
import sys

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib  # type: ignore[no-redef]
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_NAMES = ("cases", "effective", "manifest", "grammar")
INTEGER_RE = re.compile(r"-?(?:0|[1-9][0-9]*)\Z")
DECIMAL_RE = re.compile(r"-?(?:0|[1-9][0-9]*)\.[0-9]+\Z")
DIGITS_RE = re.compile(r"[0-9]+\Z")
FRACTION_RE = re.compile(r"(-?(?:0|[1-9][0-9]*))/([1-9][0-9]*)\Z")
NUMERAL_ONLY = frozenset(
    {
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
        "features",
    }
)
CURRENCY_ONLY = frozenset({"currency", "cents", "separator", "omit_zero_minor"})


@dataclass(frozen=True, slots=True)
class CaseRecord:
    id: str
    source: str
    index: int
    status: str
    values: Mapping[str, Any]


@dataclass(frozen=True, slots=True)
class ValidationReport:
    records: tuple[CaseRecord, ...]
    errors: tuple[str, ...]
    gaps: tuple[str, ...]
    case_count: int
    by_status: Mapping[str, int]


def _toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as stream:
        return tomllib.load(stream)


def _schema(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    Draft202012Validator.check_schema(value)
    return value


def _schema_errors(schema: dict[str, Any], value: Any, source: str) -> list[str]:
    validator = Draft202012Validator(schema)
    problems = []
    for error in sorted(
        validator.iter_errors(value),
        key=lambda item: (list(map(str, item.absolute_path)), item.message),
    ):
        location = ".".join(str(part) for part in error.absolute_path) or "$"
        problems.append(f"{source} {location}: {error.message}")
    return problems


def _freeze(value: Any) -> Any:
    if isinstance(value, dict):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    return value


def _safe_relative_path(
    value: str, locale: str, root: Path
) -> tuple[Path | None, str | None]:
    if not isinstance(value, str):
        return None, f"corpus path must be a string, got {value!r}"
    path = PurePosixPath(value)
    if (
        path.is_absolute()
        or not path.parts
        or any(part in {".", ".."} for part in path.parts)
    ):
        return None, f"unsafe corpus path {value!r}"
    if len(path.parts) != 1 or path.suffix != ".toml":
        return None, f"corpus path must be a locale-local TOML filename: {value!r}"
    cases_root = root / "conformance" / "cases"
    locale_root = cases_root / locale
    candidate = locale_root / Path(*path.parts)
    if cases_root.is_symlink() or locale_root.is_symlink() or candidate.is_symlink():
        return (
            None,
            f"symlink is not allowed in corpus path {candidate.relative_to(root)}",
        )
    try:
        candidate.resolve().relative_to(cases_root.resolve())
    except ValueError:
        return None, f"corpus path escapes cases root: {value!r}"
    return candidate, None


def _profile_errors(
    record: dict[str, Any], grammar: dict[str, Any], source: str
) -> list[str]:
    errors: list[str] = []
    matches = [
        profile
        for profile in grammar["profile"]
        if profile["form"] == record.get("form")
        and profile["syntax"] == record.get("syntax", "standalone")
    ]
    if not matches:
        if grammar["scope"] == "complete" and record["operation"] == "numeral":
            errors.append(
                f"{source}: request is outside complete grammar registry scope"
            )
        return errors
    if len(matches) > 1:
        errors.append(
            f"{source}: ambiguous grammar profiles for {record.get('form')}/{record.get('syntax', 'standalone')}"
        )
        return errors
    profile = matches[0]
    for feature in profile.get("required", []):
        if feature not in record:
            errors.append(f"{source} {feature}: required by declared grammar profile")
    for feature in (
        "gender",
        "case",
        "animacy",
        "grammatical_number",
        "noun_class",
        "definiteness",
        "state",
    ):
        allowed = profile.get(feature)
        if feature in record and allowed is not None and record[feature] not in allowed:
            errors.append(
                f"{source} {feature}: unsupported value {record[feature]!r} in declared grammar scope"
            )
        elif feature in record and profile.get("exhaustive", False) and allowed is None:
            errors.append(
                f"{source} {feature}: exhaustive profile has no declared inventory"
            )
    domain = profile.get("domain", {})
    if not isinstance(domain, dict):
        return errors
    if (
        record.get("input_kind") == "integer"
        and record.get("operation") == "numeral"
        and isinstance(record.get("input"), str)
        and INTEGER_RE.fullmatch(record["input"])
    ):
        value = int(record["input"])
        if value < 0 and not domain.get("allow_negative", True):
            errors.append(
                f"{source} input: negative values are outside declared grammar domain"
            )
        if "minimum" in domain and value < domain["minimum"]:
            errors.append(
                f"{source} input: value is below declared grammar minimum {domain['minimum']}"
            )
        if "maximum" in domain and value > domain["maximum"]:
            errors.append(
                f"{source} input: value is above declared grammar maximum {domain['maximum']}"
            )
    return errors


def _semantic_errors(record: dict[str, Any], source: str) -> list[str]:
    errors: list[str] = []
    operation = record.get("operation")
    kind = record.get("input_kind")
    form = record.get("form")
    raw = record.get("input")
    if not all(key in record for key in ("operation", "input_kind", "locale", "input")):
        return errors
    if operation == "numeral":
        if any(key in record for key in CURRENCY_ONLY):
            errors.append(
                f"{source}: currency-only options are not valid for numeral operation"
            )
        valid_forms = {
            "integer": {"cardinal", "ordinal", "ordinal_num", "digits", "year"},
            "decimal": {"decimal"},
            "digits": {"digits"},
            "fraction": {"fraction"},
        }
        if form not in valid_forms.get(kind, set()):
            errors.append(
                f"{source} form: {form!r} is incompatible with input_kind {kind!r}"
            )
    elif operation == "currency":
        if form is not None or any(key in record for key in NUMERAL_ONLY):
            errors.append(
                f"{source}: numeral-only options are not valid for currency operation"
            )
        if kind not in {"integer", "decimal"}:
            errors.append(
                f"{source} input_kind: currency accepts only integer or decimal"
            )
        if "currency" not in record:
            errors.append(f"{source} currency: required for currency operation")
    else:
        return errors
    if not isinstance(raw, str):
        errors.append(
            f"{source} input: must be a string, not a TOML numeric or date literal"
        )
        return errors
    if kind == "integer" and INTEGER_RE.fullmatch(raw):
        if raw == "-0":
            errors.append(f"{source} input: negative zero is not permitted for integer")
    elif kind == "decimal" and not DECIMAL_RE.fullmatch(raw):
        errors.append(
            f"{source} input: expected decimal lexical form without exponent or locale punctuation"
        )
    elif kind == "digits" and not DIGITS_RE.fullmatch(raw):
        errors.append(
            f"{source} input: expected ASCII digits with leading zeros preserved"
        )
    elif kind == "fraction":
        match = FRACTION_RE.fullmatch(raw)
        if not match:
            errors.append(
                f"{source} input: expected integer numerator and positive integer denominator"
            )
    elif kind == "integer" and not INTEGER_RE.fullmatch(raw):
        errors.append(f"{source} input: expected canonical integer lexical form")
    if "features" in record:
        features = record["features"]
        if not isinstance(features, dict) or any(
            not isinstance(value, (str, bool, list))
            or (
                isinstance(value, list)
                and not all(isinstance(item, str) for item in value)
            )
            for value in features.values()
        ):
            errors.append(
                f"{source} features: expected string, boolean, or array of strings"
            )
    return errors


def validate_corpus(
    root: Path = ROOT, locales: set[str] | None = None
) -> ValidationReport:
    root = root.resolve()
    errors: list[str] = []
    gaps: list[str] = []
    records: list[CaseRecord] = []
    status_counts = {"stable": 0, "development": 0, "planned": 0}
    conformance = root / "conformance"
    schema_dir = conformance / "schemas"
    if not root.is_dir() or not conformance.is_dir():
        return ValidationReport(
            (),
            (f"corpus root is missing: {conformance}",),
            (),
            0,
            MappingProxyType(status_counts),
        )
    schemas: dict[str, dict[str, Any]] = {}
    for name in SCHEMA_NAMES:
        path = schema_dir / f"{name}.schema.json"
        if not path.is_file():
            errors.append(f"missing schema: {path.relative_to(root)}")
            continue
        try:
            schemas[name] = _schema(path)
        except (OSError, json.JSONDecodeError, SchemaError) as exc:
            errors.append(f"invalid schema {path.relative_to(root)}: {exc}")
    manifest_path = conformance / "manifest.toml"
    if not manifest_path.is_file():
        errors.append("missing manifest: conformance/manifest.toml")
        return ValidationReport(
            (), tuple(errors), (), 0, MappingProxyType(status_counts)
        )
    try:
        manifest = _toml(manifest_path)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"conformance/manifest.toml: {exc}")
        return ValidationReport(
            (), tuple(errors), (), 0, MappingProxyType(status_counts)
        )
    if "manifest" in schemas:
        errors.extend(
            _schema_errors(schemas["manifest"], manifest, "conformance/manifest.toml")
        )
    locales_manifest = manifest.get("locales", {})
    if not isinstance(locales_manifest, dict):
        return ValidationReport(
            (), tuple(errors), (), 0, MappingProxyType(status_counts)
        )

    cases_root = conformance / "cases"
    if not cases_root.is_dir() or cases_root.is_symlink():
        errors.append("missing cases root: conformance/cases")
        return ValidationReport(
            (), tuple(errors), (), 0, MappingProxyType(status_counts)
        )
    expected: set[Path] = set()
    locale_records: dict[str, list[CaseRecord]] = {}
    grammar_by_language: dict[str, dict[str, Any]] = {}
    grammar_root = conformance / "grammar"
    if grammar_root.exists():
        for path in sorted(grammar_root.glob("*.toml")):
            if path.is_symlink():
                errors.append(
                    f"symlink is not allowed in grammar path {path.relative_to(root)}"
                )
                continue
            try:
                grammar = _toml(path)
            except (OSError, tomllib.TOMLDecodeError) as exc:
                errors.append(f"{path.relative_to(root)}: {exc}")
                continue
            source = path.relative_to(conformance).as_posix()
            if "grammar" in schemas:
                errors.extend(_schema_errors(schemas["grammar"], grammar, source))
            if not isinstance(grammar, dict) or not isinstance(
                grammar.get("profile"), list
            ):
                continue
            if grammar.get("locale") != path.stem:
                errors.append(
                    f"{source} locale: must match grammar filename {path.stem!r}"
                )
            profiles = [item for item in grammar["profile"] if isinstance(item, dict)]
            profile_keys = [(item.get("form"), item.get("syntax")) for item in profiles]
            if len(profile_keys) != len(set(profile_keys)):
                errors.append(f"{source}: duplicate form/syntax profile")
            for profile in profiles:
                domain = profile.get("domain", {})
                if not isinstance(domain, dict):
                    continue
                minimum = domain.get("minimum")
                maximum = domain.get("maximum")
                if minimum is not None and maximum is not None and minimum > maximum:
                    errors.append(f"{source}: domain minimum exceeds maximum")
            if isinstance(grammar.get("locale"), str) and all(
                isinstance(item, dict) for item in grammar["profile"]
            ):
                grammar_by_language[path.stem] = grammar

    discovered_paths: set[Path] = set()
    for path in sorted(cases_root.rglob("*")):
        if path.is_symlink():
            errors.append(
                f"symlink is not allowed in corpus tree: {path.relative_to(root)}"
            )
        elif path.is_file():
            if path.suffix != ".toml":
                errors.append(f"unlisted corpus file: {path.relative_to(root)}")
            else:
                discovered_paths.add(path.absolute())
    declared_locale_dirs = set(locales_manifest)
    for directory in sorted(path for path in cases_root.iterdir() if path.is_dir()):
        if directory.name not in declared_locale_dirs:
            errors.append(f"unlisted locale directory: {directory.relative_to(root)}")
    global_ids: dict[str, str] = {}
    request_seen: dict[str, tuple[str, str | None, str]] = {}
    for locale, config in sorted(locales_manifest.items()):
        if not isinstance(config, dict):
            errors.append(f"manifest locale {locale}: entry must be a table")
            continue
        status = config.get("status")
        if status not in status_counts:
            continue
        status_counts[status] += 1
        required_files = config.get("required_files", [])
        optional_files = config.get("optional_files", [])
        required_ids = config.get("required_ids", [])
        file_maturity = config.get("file_maturity", {})
        required_ids_by_file = config.get("required_ids_by_file", {})
        if not isinstance(file_maturity, dict) or not all(
            isinstance(filename, str) and isinstance(file_status, str)
            for filename, file_status in file_maturity.items()
        ):
            errors.append(
                f"manifest locale {locale}: file_maturity must map filenames to statuses"
            )
            file_maturity = {}
        if not isinstance(required_ids_by_file, dict) or not all(
            isinstance(filename, str)
            and isinstance(ids, list)
            and all(isinstance(case_id, str) for case_id in ids)
            for filename, ids in required_ids_by_file.items()
        ):
            errors.append(
                f"manifest locale {locale}: required_ids_by_file must map filenames to ID lists"
            )
            required_ids_by_file = {}
        if not all(
            isinstance(items, list) and all(isinstance(item, str) for item in items)
            for items in (required_files, optional_files, required_ids)
        ):
            errors.append(
                f"manifest locale {locale}: file and ID lists must contain strings"
            )
            continue
        listed = required_files + optional_files
        if len(listed) != len(set(listed)):
            errors.append(f"manifest locale {locale}: duplicate corpus path")
        paths: dict[str, Path] = {}
        for relative in file_maturity:
            if relative not in required_files:
                errors.append(
                    f"manifest locale {locale}: file_maturity override must name a required file: {relative}"
                )
        for relative in required_ids_by_file:
            if relative not in required_files:
                errors.append(
                    f"manifest locale {locale}: required_ids_by_file must name a required file: {relative}"
                )
        for relative, file_status in file_maturity.items():
            if file_status == "stable" and relative not in required_ids_by_file:
                errors.append(
                    f"manifest locale {locale}: stable file override requires file-scoped required IDs: {relative}"
                )
        mapped_ids = [
            case_id
            for ids in required_ids_by_file.values()
            if isinstance(ids, list)
            for case_id in ids
            if isinstance(case_id, str)
        ]
        if len(mapped_ids) != len(set(mapped_ids)):
            errors.append(
                f"manifest locale {locale}: duplicate file-scoped required ID"
            )
        if set(mapped_ids) & set(required_ids):
            errors.append(
                f"manifest locale {locale}: file-scoped IDs must not repeat required_ids"
            )
        for relative in listed:
            path, problem = _safe_relative_path(relative, locale, root)
            if problem:
                errors.append(f"manifest locale {locale}: {problem}")
                continue
            assert path is not None
            paths[relative] = path
            expected.add(path.absolute())
        for relative in required_files:
            path = paths.get(relative)
            if path is None or not path.is_file():
                message = (
                    f"missing required file: conformance/cases/{locale}/{relative}"
                )
                if file_maturity.get(relative, status) == "stable":
                    errors.append(message)
                else:
                    gaps.append(message)
        for relative, path in sorted(paths.items()):
            file_status = file_maturity.get(relative, status)
            if not path.is_file():
                continue
            source = path.relative_to(conformance).as_posix()
            try:
                raw_file = _toml(path)
            except (OSError, tomllib.TOMLDecodeError) as exc:
                errors.append(f"{source}: {exc}")
                continue
            if "cases" in schemas:
                errors.extend(_schema_errors(schemas["cases"], raw_file, source))
            defaults = raw_file.get("defaults", {})
            tests = raw_file.get("test", [])
            if not isinstance(defaults, dict) or not isinstance(tests, list):
                continue
            for index, raw_case in enumerate(tests, 1):
                if not isinstance(raw_case, dict):
                    continue
                case_id = raw_case.get("id", f"index-{index}")
                record_source = f"{source} [{case_id}]"
                effective = dict(defaults)
                effective.update(raw_case)
                if "effective" in schemas:
                    errors.extend(
                        _schema_errors(schemas["effective"], effective, record_source)
                    )
                errors.extend(_semantic_errors(effective, record_source))
                if not isinstance(case_id, str):
                    continue
                previous = global_ids.get(case_id)
                if previous is not None:
                    errors.append(
                        f"duplicate global id {case_id!r}: {previous} and {record_source}"
                    )
                else:
                    global_ids[case_id] = record_source
                language = str(effective.get("locale", "")).split("-", 1)[0].lower()
                if language != locale:
                    errors.append(
                        f"{record_source} locale: requested locale family {language!r} does not match directory {locale!r}"
                    )
                grammar = grammar_by_language.get(language)
                if grammar:
                    errors.extend(_profile_errors(effective, grammar, record_source))
                if "input" in effective and (
                    "outputs" in effective or "output_predicates" in effective
                ):
                    normalized = {
                        key: value
                        for key, value in effective.items()
                        if key not in {"id", "outputs", "output_predicates", "note"}
                    }
                    signature = json.dumps(
                        normalized,
                        ensure_ascii=False,
                        sort_keys=True,
                        separators=(",", ":"),
                        default=str,
                    )
                    expectation = json.dumps(
                        {
                            "outputs": effective.get("outputs"),
                            "output_predicates": effective.get("output_predicates", []),
                        },
                        ensure_ascii=False,
                        sort_keys=True,
                        separators=(",", ":"),
                        default=str,
                    )
                    duplicate = request_seen.get(signature)
                    note = effective.get("note")
                    if duplicate:
                        old_expectation, old_note, old_source = duplicate
                        if expectation != old_expectation:
                            errors.append(
                                f"duplicate effective request has conflicting outputs or predicates: {old_source} and {record_source}"
                            )
                        elif not (
                            isinstance(note, str)
                            and note.startswith("migration-duplicate:")
                            and note == old_note
                        ):
                            errors.append(
                                f"duplicate effective request needs a shared migration-duplicate note: {old_source} and {record_source}"
                            )
                    else:
                        request_seen[signature] = (expectation, note, record_source)
                record = CaseRecord(
                    case_id, source, index, file_status, _freeze(effective)
                )
                locale_records.setdefault(locale, []).append(record)
                if locales is None or any(
                    selected.casefold() == language
                    or selected.casefold()
                    == str(effective.get("locale", "")).casefold()
                    for selected in locales
                ):
                    records.append(record)
        for relative, expected_ids in required_ids_by_file.items():
            if not isinstance(expected_ids, list) or not all(
                isinstance(case_id, str) for case_id in expected_ids
            ):
                continue
            source = f"cases/{locale}/{relative}"
            present_file_ids = {
                record.id
                for record in locale_records.get(locale, [])
                if record.source == source
            }
            missing_file_ids = sorted(set(expected_ids) - present_file_ids)
            unregistered_ids = sorted(present_file_ids - set(expected_ids))
            if file_maturity.get(relative, status) == "stable" and unregistered_ids:
                errors.append(
                    f"manifest locale {locale}: stable file {relative} has unregistered test IDs: "
                    f"{', '.join(unregistered_ids)}"
                )
            if missing_file_ids:
                message = (
                    f"manifest locale {locale}: missing required test IDs in {relative}: "
                    f"{', '.join(missing_file_ids)}"
                )
                if file_maturity.get(relative, status) == "stable":
                    errors.append(message)
                else:
                    gaps.append(message)
        required_id_set = set(required_ids)
        present_ids = {record.id for record in locale_records.get(locale, [])}
        missing_ids = sorted(required_id_set - present_ids)
        if missing_ids:
            message = f"manifest locale {locale}: missing required test IDs {', '.join(missing_ids)}"
            if status == "stable":
                errors.append(message)
            else:
                gaps.append(message)

    for path in sorted(discovered_paths - expected):
        errors.append(f"unlisted corpus file: {path.relative_to(root)}")
    if sum(status_counts.values()) == 0:
        errors.append("manifest declares no locales")
    has_stable_declaration = status_counts["stable"] or any(
        isinstance(config, dict)
        and isinstance(config.get("file_maturity", {}), dict)
        and any(
            status == "stable" for status in config.get("file_maturity", {}).values()
        )
        for config in locales_manifest.values()
    )
    has_stable_records = any(
        record.status == "stable"
        for locale_records_for_locale in locale_records.values()
        for record in locale_records_for_locale
    )
    if has_stable_declaration and not has_stable_records:
        errors.append("stable corpus is empty")
    if locales is not None and not records:
        errors.append(f"no cases selected for locales: {', '.join(sorted(locales))}")
    return ValidationReport(
        tuple(records),
        tuple(sorted(set(errors))),
        tuple(sorted(set(gaps))),
        len(records),
        MappingProxyType(status_counts),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--locale", action="append", dest="locales")
    parser.add_argument(
        "--json", action="store_true", help="write deterministic JSON report"
    )
    args = parser.parse_args(argv)
    report = validate_corpus(args.root, set(args.locales) if args.locales else None)
    result = {
        "case_count": report.case_count,
        "by_status": dict(report.by_status),
        "gaps": list(report.gaps),
        "errors": list(report.errors),
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    else:
        for gap in report.gaps:
            print(f"GAP: {gap}")
        for error in report.errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(
            f"Validated {report.case_count} selected cases; locales by status: {dict(report.by_status)}"
        )
    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
