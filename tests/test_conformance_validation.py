from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft4Validator

from conformance.tooling.loader import load_records
from conformance.tooling.validate import ROOT, validate_corpus


def _tree(tmp_path: Path, case_text: str, *, status: str = "stable") -> Path:
    root = tmp_path / "project"
    suffix = 1
    while root.exists():
        suffix += 1
        root = tmp_path / f"project-{suffix}"
    shutil.copytree(ROOT / "conformance" / "schemas", root / "conformance" / "schemas")
    cases = root / "conformance" / "cases" / "en"
    cases.mkdir(parents=True)
    (root / "conformance" / "manifest.toml").write_text(
        f'schema_version = 1\n[locales.en]\nstatus = "{status}"\nrequired_files = ["cases.toml"]\n',
        encoding="utf-8",
    )
    (cases / "cases.toml").write_text(case_text, encoding="utf-8")
    return root


def _single_case(**fields: str) -> str:
    data = {
        "id": 'id = "en-one"',
        "input": 'input = "1"',
        "outputs": 'outputs = ["one"]',
        "operation": 'operation = "numeral"',
        "input_kind": 'input_kind = "integer"',
        "locale": 'locale = "en"',
        "form": 'form = "cardinal"',
    }
    data.update(fields)
    return "[[test]]\n" + "\n".join(data.values()) + "\n"


def test_committed_corpus_validates_and_defaults_are_immutable() -> None:
    report = validate_corpus()
    assert report.errors == ()
    assert report.gaps == ()
    assert report.by_status == {"stable": 22, "development": 38, "planned": 0}
    assert report.case_count == 669
    assert (
        len(
            [
                record
                for record in report.records
                if record.source.endswith("/regional.toml")
            ]
        )
        == 33
    )
    record = next(record for record in report.records if record.id == "en-us-year-2001")
    assert record.values["form"] == "year"
    assert record.values["outputs"] == ("two thousand one",)
    try:
        record.values["form"] = "cardinal"
    except TypeError:
        pass
    else:
        raise AssertionError("normalized case record must be immutable")


def test_each_missing_german_matrix_cell_fails_validation(tmp_path: Path) -> None:
    root = tmp_path / "project"
    shutil.copytree(ROOT / "conformance", root / "conformance")
    manifest_path = root / "conformance/manifest.toml"
    manifest = manifest_path.read_text(encoding="utf-8")
    manifest_path.write_text(
        manifest.replace(
            '[locales.de]\nstatus = "development"',
            '[locales.de]\nstatus = "stable"',
        ),
        encoding="utf-8",
    )

    case_path = root / "conformance/cases/de/cardinal-agreement.toml"
    original = case_path.read_text(encoding="utf-8")
    prefix, *blocks = original.split("\n[[test]]\n")
    assert len(blocks) == 12
    case_ids = [
        "de-one-masculine-nominative",
        "de-one-feminine-nominative",
        "de-one-neuter-nominative",
        "de-one-masculine-accusative",
        "de-one-feminine-accusative",
        "de-one-neuter-accusative",
        "de-one-masculine-dative",
        "de-one-feminine-dative",
        "de-one-neuter-dative",
        "de-one-masculine-genitive",
        "de-one-feminine-genitive",
        "de-one-neuter-genitive",
    ]

    for case_id in case_ids:
        remaining = [block for block in blocks if f'id = "{case_id}"' not in block]
        assert len(remaining) == 11
        case_path.write_text(
            prefix + "\n[[test]]\n" + "\n[[test]]\n".join(remaining),
            encoding="utf-8",
        )
        report = validate_corpus(root, {"de"})
        assert any(
            "missing required test IDs" in error and case_id in error
            for error in report.errors
        )


def test_unknown_defaults_and_test_keys_are_rejected(tmp_path: Path) -> None:
    root = _tree(
        tmp_path,
        '[defaults]\nlocal = "en"\n[[test]]\nid = "en-one"\ninput = "1"\noutputs = ["one"]\n',
    )
    report = validate_corpus(root)
    assert any("local" in error for error in report.errors)


def test_missing_effective_fields_and_currency_rules_are_rejected(
    tmp_path: Path,
) -> None:
    root = _tree(
        tmp_path,
        '[[test]]\nid = "en-one"\ninput = "1"\noutputs = ["one"]\noperation = "currency"\ninput_kind = "integer"\nlocale = "en"\n',
    )
    report = validate_corpus(root)
    assert any("currency" in error for error in report.errors)


def test_numeric_lexical_rules_preserve_digits_decimal_and_fraction(
    tmp_path: Path,
) -> None:
    text = """[[test]]
id = "en-digits-001"
input = "001"
outputs = ["zero zero one"]
operation = "numeral"
input_kind = "digits"
locale = "en"
form = "digits"

[[test]]
id = "en-decimal-1-00"
input = "1.00"
outputs = ["one point zero zero"]
operation = "numeral"
input_kind = "decimal"
locale = "en"
form = "decimal"

[[test]]
id = "en-fraction-2-4"
input = "2/4"
outputs = ["two fourths"]
operation = "numeral"
input_kind = "fraction"
locale = "en"
form = "fraction"
"""
    root = _tree(tmp_path, text)
    assert validate_corpus(root).errors == ()
    case_path = root / "conformance/cases/en/cases.toml"
    case_path.write_text(text.replace('input = "001"', "input = 1"), encoding="utf-8")
    assert any("input" in error for error in validate_corpus(root).errors)


def test_invalid_lexical_numbers_and_negative_zero_fail(tmp_path: Path) -> None:
    root = _tree(tmp_path, _single_case(input='input = "-0"'))
    assert any("negative zero" in error for error in validate_corpus(root).errors)
    root = _tree(tmp_path, _single_case(input='input = "1e3"'))
    assert any("lexical form" in error for error in validate_corpus(root).errors)


def test_malformed_toml_and_duplicate_keys_report_source(tmp_path: Path) -> None:
    root = _tree(tmp_path, '[[test]]\nid = "en-one"\nid = "en-two"\n')
    report = validate_corpus(root)
    assert any(
        "cases/en/cases.toml" in error and "Cannot overwrite" in error
        for error in report.errors
    )


def test_duplicate_ids_and_duplicate_effective_requests_are_checked(
    tmp_path: Path,
) -> None:
    duplicate_id = _single_case() + _single_case()
    root = _tree(tmp_path, duplicate_id)
    assert any("duplicate global id" in error for error in validate_corpus(root).errors)
    conflicting = _single_case() + _single_case(
        outputs='outputs = ["one numeral"]', id='id = "en-one-alt"'
    )
    root = _tree(tmp_path, conflicting)
    assert any("conflicting outputs" in error for error in validate_corpus(root).errors)
    migration = _single_case(
        note='note = "migration-duplicate:source-1"'
    ) + _single_case(
        id='id = "en-one-copy"', note='note = "migration-duplicate:source-1"'
    )
    root = _tree(tmp_path, migration)
    assert not any(
        "duplicate effective request" in error for error in validate_corpus(root).errors
    )


def test_missing_stable_file_is_error_and_development_file_is_gap(
    tmp_path: Path,
) -> None:
    root = _tree(tmp_path, _single_case())
    file = root / "conformance/cases/en/cases.toml"
    file.unlink()
    assert any(
        "missing required file" in error for error in validate_corpus(root).errors
    )
    root = _tree(tmp_path, _single_case(), status="development")
    (root / "conformance/cases/en/cases.toml").unlink()
    report = validate_corpus(root)
    assert not report.errors
    assert any("missing required file" in gap for gap in report.gaps)


def test_unlisted_files_locale_paths_and_empty_stable_selection_fail(
    tmp_path: Path,
) -> None:
    root = _tree(tmp_path, _single_case())
    (root / "conformance/cases/en/extra.toml").write_text(
        _single_case(), encoding="utf-8"
    )
    (root / "conformance/cases/en/notes.txt").write_text("unlisted", encoding="utf-8")
    (root / "conformance/cases/fr").mkdir()
    report = validate_corpus(root)
    assert any("unlisted corpus file" in error for error in report.errors)
    assert any("unlisted locale directory" in error for error in report.errors)
    assert any(
        "no cases selected" in error for error in validate_corpus(root, {"fr"}).errors
    )


def test_manifest_path_escape_is_rejected(tmp_path: Path) -> None:
    root = _tree(tmp_path, _single_case())
    manifest = root / "conformance/manifest.toml"
    manifest.write_text(
        'schema_version = 1\n[locales.en]\nstatus = "stable"\nrequired_files = ["../outside.toml"]\n',
        encoding="utf-8",
    )
    assert any("unsafe corpus path" in error for error in validate_corpus(root).errors)


def test_grammar_profile_rejects_bad_values_and_out_of_domain_inputs(
    tmp_path: Path,
) -> None:
    root = tmp_path / "grammar-project"
    shutil.copytree(ROOT / "conformance" / "schemas", root / "conformance/schemas")
    cases = root / "conformance/cases/de"
    cases.mkdir(parents=True)
    (root / "conformance/manifest.toml").write_text(
        'schema_version = 1\n[locales.de]\nstatus = "stable"\nrequired_files = ["cases.toml"]\n',
        encoding="utf-8",
    )
    (root / "conformance/grammar").mkdir()
    (root / "conformance/grammar/de.toml").write_text(
        'locale = "de"\nscope = "partial"\n[[profile]]\nform = "cardinal"\nsyntax = "attributive"\ngender = ["masculine"]\ncase = ["nominative"]\nrequired = ["gender", "case"]\nexhaustive = true\n[profile.domain]\nminimum = 1\nmaximum = 1\nallow_negative = false\n',
        encoding="utf-8",
    )
    case = _single_case(
        input='input = "2"',
        locale='locale = "de"',
        syntax='syntax = "attributive"',
        gender='gender = "feminine"',
        case='case = "nominative"',
    )
    (cases / "cases.toml").write_text(case, encoding="utf-8")
    report = validate_corpus(root)
    assert any("unsupported value 'feminine'" in error for error in report.errors)
    assert any("above declared grammar maximum 1" in error for error in report.errors)


def test_validator_cli_is_deterministic_from_another_working_directory(
    tmp_path: Path,
) -> None:
    root = _tree(tmp_path, _single_case())
    command = [
        sys.executable,
        "-m",
        "conformance.tooling.validate",
        "--root",
        str(root),
        "--json",
    ]
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    first = subprocess.run(
        command, cwd=tmp_path, env=env, capture_output=True, text=True, check=False
    )
    second = subprocess.run(
        command, cwd=tmp_path, env=env, capture_output=True, text=True, check=False
    )
    assert first.returncode == second.returncode == 0
    assert first.stdout == second.stdout


def test_validator_imports_without_importing_runtime_library() -> None:
    script = """
import builtins
original = builtins.__import__
def guarded(name, *args, **kwargs):
    if name == "numeralform" or name.startswith("numeralform."):
        raise AssertionError("validator imported runtime library")
    return original(name, *args, **kwargs)
builtins.__import__ = guarded
from conformance.tooling.validate import validate_corpus
assert validate_corpus().errors == ()
"""
    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=ROOT,
        env=dict(os.environ, PYTHONPATH=str(ROOT)),
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_taplo_projection_uses_supported_draft4_schema() -> None:
    schema_path = ROOT / "conformance/schemas/cases.taplo.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft4Validator.check_schema(schema)
    assert schema["$schema"].endswith("draft-04/schema#")


def test_validator_cli_resolves_root_from_another_working_directory(
    tmp_path: Path,
) -> None:
    script = ROOT / "conformance/tooling/validate.py"
    result = subprocess.run(
        [sys.executable, str(script), "--json"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["case_count"] == 669


def test_german_file_maturity_keeps_decimal_stable_and_agreement_opt_in(
    tmp_path: Path,
) -> None:
    experimental = _single_case(
        id='id = "de-one-experimental"',
        locale='locale = "de"',
        outputs="",
        output_predicates='output_predicates = [{ kind = "nfc" }]',
    )
    root = _tree(tmp_path, experimental, status="development")
    cases = root / "conformance/cases/en"
    cases.rename(root / "conformance/cases/de")
    stable_case = _single_case(
        id='id = "de-decimal-stable-fixture"',
        input='input = "1.20"',
        input_kind='input_kind = "decimal"',
        locale='locale = "de"',
        form='form = "decimal"',
        outputs="",
        output_predicates='output_predicates = [{ kind = "nfc" }]',
    )
    de_cases = root / "conformance/cases/de"
    (de_cases / "cases.toml").rename(de_cases / "agreement.toml")
    (de_cases / "decimal-localization.toml").write_text(stable_case, encoding="utf-8")
    (root / "conformance/manifest.toml").write_text(
        "schema_version = 1\n"
        "[locales.de]\n"
        'status = "development"\n'
        'required_files = ["agreement.toml", "decimal-localization.toml"]\n'
        'required_ids = ["de-one-experimental"]\n'
        'file_maturity = { "decimal-localization.toml" = "stable" }\n'
        'required_ids_by_file = { "decimal-localization.toml" = ["de-decimal-stable-fixture"] }\n',
        encoding="utf-8",
    )

    report = validate_corpus(root, {"de"})
    assert report.errors == ()
    assert {record.id: record.status for record in report.records} == {
        "de-one-experimental": "development",
        "de-decimal-stable-fixture": "stable",
    }
    assert [record.id for record in load_records(root, locales={"de"})] == [
        "de-decimal-stable-fixture"
    ]
    assert {
        record.id
        for record in load_records(root, locales={"de"}, include_development=True)
    } == {"de-one-experimental", "de-decimal-stable-fixture"}


def test_predicate_only_cases_validate_and_bad_predicates_are_rejected(
    tmp_path: Path,
) -> None:
    valid = _single_case(
        outputs="",
        output_predicates='output_predicates = [{ kind = "suffix", value = "one" }]',
    )
    root = _tree(tmp_path, valid)
    report = validate_corpus(root)
    assert report.errors == ()
    assert report.records[0].values["output_predicates"][0]["kind"] == "suffix"

    invalid = _single_case(
        outputs="",
        output_predicates='output_predicates = [{ kind = "nfc", value = "NFC" }]',
    )
    report = validate_corpus(_tree(tmp_path, invalid))
    assert any("output_predicates" in error for error in report.errors)


def test_file_level_maturity_preserves_stable_default_and_required_ids(
    tmp_path: Path,
) -> None:
    root = _tree(tmp_path, _single_case(), status="development")
    cases = root / "conformance/cases/en"
    (cases / "cases.toml").rename(cases / "experimental.toml")
    stable_path = cases / "stable.toml"
    stable_path.write_text(
        _single_case(
            id='id = "en-two"', input='input = "2"', outputs='outputs = ["two"]'
        ),
        encoding="utf-8",
    )
    (root / "conformance/manifest.toml").write_text(
        "schema_version = 1\n"
        "[locales.en]\n"
        'status = "development"\n'
        'required_files = ["experimental.toml", "stable.toml"]\n'
        'required_ids = ["en-one"]\n'
        'file_maturity = { "stable.toml" = "stable" }\n'
        'required_ids_by_file = { "stable.toml" = ["en-two"] }\n',
        encoding="utf-8",
    )

    report = validate_corpus(root)
    assert report.errors == ()
    assert {record.id: record.status for record in report.records} == {
        "en-one": "development",
        "en-two": "stable",
    }
    assert [record.id for record in load_records(root)] == ["en-two"]
    assert {record.id for record in load_records(root, include_development=True)} == {
        "en-one",
        "en-two",
    }

    stable_path.write_text(
        _single_case(
            id='id = "en-two"', input='input = "2"', outputs='outputs = ["two"]'
        )
        + _single_case(
            id='id = "en-three"', input='input = "3"', outputs='outputs = ["three"]'
        ),
        encoding="utf-8",
    )
    report = validate_corpus(root)
    assert any(
        "stable file stable.toml has unregistered test IDs: en-three" in error
        for error in report.errors
    )
    stable_path.write_text(
        _single_case(
            id='id = "en-two"', input='input = "2"', outputs='outputs = ["two"]'
        ),
        encoding="utf-8",
    )

    stable_path.unlink()
    report = validate_corpus(root)
    assert any("missing required file" in error for error in report.errors)

    stable_path.write_text(_single_case(id='id = "en-other"'), encoding="utf-8")
    report = validate_corpus(root)
    assert any(
        "missing required test IDs in stable.toml: en-two" in error
        for error in report.errors
    )


def test_file_maturity_overrides_must_be_required_and_name_obligations(
    tmp_path: Path,
) -> None:
    root = _tree(tmp_path, _single_case(), status="development")
    manifest_path = root / "conformance/manifest.toml"
    manifest_path.write_text(
        "schema_version = 1\n"
        "[locales.en]\n"
        'status = "development"\n'
        'required_files = ["cases.toml"]\n'
        'file_maturity = { "cases.toml" = "stable" }\n',
        encoding="utf-8",
    )
    report = validate_corpus(root)
    assert any(
        "stable file override requires file-scoped required IDs" in error
        for error in report.errors
    )

    manifest_path.write_text(
        "schema_version = 1\n"
        "[locales.en]\n"
        'status = "development"\n'
        'required_files = ["cases.toml"]\n'
        'file_maturity = { "missing.toml" = "stable" }\n'
        'required_ids_by_file = { "missing.toml" = ["en-missing"] }\n',
        encoding="utf-8",
    )
    report = validate_corpus(root)
    assert any(
        "file_maturity override must name a required file" in error
        for error in report.errors
    )
    assert any(
        "required_ids_by_file must name a required file" in error
        for error in report.errors
    )
