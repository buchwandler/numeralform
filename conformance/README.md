# Portable conformance corpus

The corpus stores linguistic expectations as UTF-8 TOML records, separate from Python assertions. A case has a stable ID, an exact input string, explicit request properties and one or more exact accepted outputs. The files are language-neutral data. `conformance.tooling` is development tooling and is not imported by the `numeralform` runtime package.

## Quickstart

From the repository root:

```bash
python -m pip install -e '.[test]'
python -m conformance.tooling.validate
python -m pytest -q
```

The commands below run from the repository root. The CLI derives its default corpus root from its own file, so invoking `python /absolute/path/to/conformance/tooling/validate.py` also works from another working directory. It validates every listed file and all manifest/schema completeness, even when `--locale` filters the returned case set. JSON output is available with `--json`.

The default pytest integration executes stable corpus cases. The German agreement matrix remains a development obligation, so ordinary local runs require explicit opt-in; CI runs that matrix explicitly. Development cases require explicit opt-in:

```bash
python -m pytest -q tests/test_conformance.py --conformance-development --conformance-locale de
```

`--conformance-locale` may be repeated. A language family such as `en` selects its cases, while an exact locale such as `en-US` selects that locale's cases. An empty selection or an invalid corpus is a collection error, not a passing empty suite. Unsupported stable requests fail; they are never skipped or xfailed.

## Layout and maturity

- `manifest.toml` lists every locale family, maturity, required and optional case files, optional required test IDs, and backward-compatible per-file maturity overrides with file-scoped required IDs.
- `schemas/` contains the authoritative Draft 2020-12 raw case, merged effective case, manifest, and grammar schemas. `cases.taplo.schema.json` is a Draft 4 editor projection only.
- `cases/<family>/` contains TOML files. Every case file must be listed in its locale manifest entry.
- `grammar/<locale>.toml` contains portable grammar declarations. It is intentionally partial unless `scope = "complete"` is explicit.
- `tooling/` contains validation, loading and the Python adapter.
- `migrations/` records source mapping when existing Python assertions move to the corpus.

`stable` means the listed corpus obligations are required and run by default. `development` means the data is validated, but absent required files or IDs are reported as gaps; execution is opt-in. `planned` declares future work and does not require execution. Each record inherits its locale status unless its required file has a `file_maturity` override. An override may be `stable`, `development` or `planned`. A stable override must name every case ID in `required_ids_by_file` for that file. Missing files or IDs, and unregistered IDs added to the file, are errors even when the locale is otherwise development. Existing manifests without these optional fields keep their current behavior. These statuses describe corpus maturity, not overall runtime locale maturity. No corpus-wide percentage claims linguistic completeness.

Unknown locale directories, unlisted files, path traversal, absolute paths and symlink escapes are errors. Stable required files and required IDs must exist. Optional files may be absent. All present files, including development and planned files, are structurally and semantically validated.

## Case format

A file contains an optional `[defaults]` table and a nonempty `[[test]]` array. The canonical record key is `test`. Each test requires `id` and `input`, plus at least one of `outputs` or `output_predicates`. IDs are globally unique lowercase ASCII slugs and are not generated from array position. Put `operation`, `input_kind` and `locale` explicitly on the test or in defaults. Numeral operations also require an effective `form`.

Defaults contain request properties only. Merge them shallowly; a test overrides a default. `features` replaces the whole mapping and is not deep-merged. There are no implicit filename-based defaults and TOML `null` is not used. If a migrated API call relied on inferred form, save its effective form in the corpus and keep an API inference test in Python.

### Request fields

| Field                                                       | Meaning                                                                                                                                                                                             |
| ----------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `operation`                                                 | `numeral` or `currency`.                                                                                                                                                                            |
| `input_kind`                                                | `integer`, `decimal`, `digits` or `fraction`; independent of rendering form.                                                                                                                        |
| `input`                                                     | Exact ASCII lexical value as a TOML string.                                                                                                                                                         |
| `locale`                                                    | Explicit requested locale tag. Preserve region and script; do not replace it with a resolved fallback. Syntax is validated without asking the Python runtime which locales are installed.           |
| `form`                                                      | Required for numeral: `cardinal`, `ordinal`, `ordinal_num`, `digits`, `decimal`, `fraction` or `year`. It is not a currency option.                                                                 |
| `syntax`                                                    | Optional existing value: `standalone`, `attributive`, `substantive`, `ordinal-adjectival` or `counter`. Omission uses the existing API standalone default.                                          |
| `gender`                                                    | `masculine`, `feminine`, `neuter` or `common`. Locale grammar can restrict it.                                                                                                                      |
| `case`, `animacy`                                           | Nonempty canonical lowercase tokens; locale inventories validate declared scopes.                                                                                                                   |
| `grammatical_number`, `noun_class`, `definiteness`, `state` | Optional existing morphology string properties.                                                                                                                                                     |
| `style`                                                     | Optional nonempty locale-specific token. It is not globally enumerated.                                                                                                                             |
| `features`                                                  | Optional mapping of string names to strings, booleans or arrays of strings. The adapter converts arrays to tuples.                                                                                  |
| `currency`                                                  | Uppercase three-letter code, required for currency requests. Runtime currency support is checked by executing the case.                                                                             |
| `cents`, `separator`, `omit_zero_minor`                     | Optional supported `render_currency` options. Do not send numeral-only fields to currency.                                                                                                          |
| `outputs`                                                   | Optional nonempty unique array of exact accepted outputs. Every output must also satisfy `output_predicates` when both are present.                                                                 |
| `output_predicates`                                         | Optional nonempty array of portable output predicates. All listed predicates must hold. Use it alone to preserve a predicate-only assertion, or together with `outputs` to retain both constraints. |
| `note`                                                      | Optional explanation/source mapping; never passed to a renderer.                                                                                                                                    |

The adapter explicitly allowlists numeral and currency arguments. It does not forward metadata or silently discard unknown options.

### Numeric lexical forms

- Integer: `^-?(0|[1-9][0-9]*)$`. Integer `-0` is rejected.
- Decimal: `^-?(0|[1-9][0-9]*)\.[0-9]+$`. No exponent or locale punctuation. Fractional zeroes are preserved.
- Digits: `^[0-9]+$`. Leading zeroes are significant.
- Fraction: `^-?(0|[1-9][0-9]*)/[1-9][0-9]*$`. Denominators are positive. Fraction components are preserved, not reduced.

The lexical string is decoded into an `int`, `Decimal`, `DigitSequence` or `FractionNumber`. No binary float, TOML numeric literal, boolean or date is accepted. `Decimal` keeps its written scale; the current runtime's signed-zero behavior remains governed by its existing model.

`input_kind` and form must be compatible. Integer input may use cardinal, ordinal, ordinal numeric, digits or year form. Decimal input uses decimal form, digits input uses digits form, and fraction input uses fraction form. Currency accepts integer or decimal input only.

### Exact outputs

When `outputs` is present, a returned value must be in that array using exact Unicode string equality. Do not trim, normalize, case-fold, collapse spaces, remove punctuation or compare fuzzily. One output expresses a deterministic regression. Multiple outputs mean any one exact value is accepted; `render` still returns one string, not a list. Do not add a linguistically plausible alternative without approving that policy.

`output_predicates` are conjunctive. `prefix`, `suffix`, `contains` and `not_contains` use exact substring comparisons; `not_equals` requires exact string inequality; `nfc` requires the output to equal its Unicode NFC normalization. Predicate values are nonempty strings. If `outputs` and predicates are both present, exact membership and every predicate must pass. This additive schema-v1 extension preserves suffix, substring, forbidden-token, inequality and normalization assertions without inventing full expected outputs.

## Grammar profiles

A grammar file is a portable declaration, not a reflection of Python capabilities. A profile is scoped by `form` and `syntax`; use its declared feature inventories, `required` fields and optional integer domain. Profiles for the same locale must have unique form/syntax pairs. `exhaustive = true` means the declared profile is complete for its stated scope; explicit dimensions without an inventory are rejected. `scope = "partial"` leaves undeclared legacy scopes open and reports no claim of completeness. `scope = "complete"` makes requests outside declared profiles invalid.

The validator is runtime-independent. Compare grammar profiles with Python `capabilities()` and `supports()` separately in Python tests. Keep locale extensions in the existing model vocabulary; do not invent parallel grammar enums or prohibit unrelated legacy forms.

## Validation and diagnostics

The independent validator pipeline checks local schemas, manifest completeness, raw TOML, shallow defaults, effective requests, numeric lexemes, grammar constraints, duplicate IDs and duplicate requests. Duplicate requests with different exact outputs or predicates are errors. Identical expectation duplicates require a shared `migration-duplicate:` note, retained only when source mapping requires both records. File-scoped required IDs are checked in their named file and use that file's effective maturity.

```bash
python -m conformance.tooling.validate
python -m conformance.tooling.validate --locale en
python -m conformance.tooling.validate --locale de --json
```

Errors include a corpus-relative path, test ID or index, property path, expected constraint and actual value. The validator checks schemas with the installed `jsonschema` library and resolves no remote references. It has no import or dependency on the numeralform runtime. Full CI runs validation without locale filters before runtime execution.

## Editor support

Taplo supports per-file `#:schema` directives and Draft 4 schemas. Case TOML files associate `../../schemas/cases.taplo.schema.json`, a local Draft 4 projection with key/type/enum assistance. The authoritative schemas use Draft 2020-12, which Taplo's documented validator does not support. The projection cannot validate merged defaults, manifest file presence, global IDs, numeric cross-field rules or grammar coverage. The offline Python validator remains authoritative. This repository does not require Taplo in CI.

## Contributing and review checklist

1. Choose a locale-family directory and add stable, descriptive case IDs.
2. Add every file to `manifest.toml`; add named `required_ids` or `required_ids_by_file` for specific obligations. Any stable per-file maturity override must include file-scoped IDs. Do not infer request properties from paths.
3. Keep input strings exact and record the full effective request. Use multiple outputs only when each is an approved exact alternative; use output predicates only when they preserve the source assertion's exact comparison.
4. Add or update a grammar profile only for its declared form/syntax scope. Do not infer runtime support or promote maturity from file presence.
5. Run the standalone validator, then the stable pytest suite. Use explicit development/locale flags when reviewing draft behavior.
6. For migrations, record source functions/locations and expanded assertion counts. Run old and new expectations together and compare exact outputs or identical predicate semantics before removing redundant Python tests.
7. Keep API typing, metadata, exception, compatibility, runtime-isolation and invalid-input contracts as Python tests when they do not fit valid corpus cases.
8. Review normalized request types, alternatives, expected outputs and locale/currency options. Verify no runtime dependencies or benchmark fixtures entered the wheel.

### Python output literal audit

CI runs `python -m conformance.tooling.audit_python_outputs`. This conservative AST guard flags equality assertions that compare supported renderer calls or their result text with string literals. It does not resolve aliases, parameterized expected variables, helper results or dynamic values, so it is not a complete detector. Reviewed exceptions are exact by test path, function and output string in `conformance/tooling/audit_python_outputs.py`, with a reason for each entry. The current allowlist covers only language-neutral `GenericLocaleRenderer` passthrough checks. New exceptions require review; portable linguistic outputs belong in TOML.

Schema v1 accepts only additive optional fields that preserve existing manifest and case behavior. Do not silently reinterpret existing fields; any incompatible change requires a new schema version and migration guidance. Future non-Python adapters should consume the same exact strings, predicate semantics and numeric forms without Python expression data.

Source mappings are in [`migrations/en-regional-v1.md`](migrations/en-regional-v1.md), [`migrations/rendering-en-baseline-v1.md`](migrations/rendering-en-baseline-v1.md), [`migrations/rendering-es-baseline-v1.md`](migrations/rendering-es-baseline-v1.md), [`migrations/rendering-pt-tens-v1.md`](migrations/rendering-pt-tens-v1.md), [`migrations/rendering-sv-ordinal-v1.md`](migrations/rendering-sv-ordinal-v1.md) and [`migrations/rendering-ru-gender-v1.md`](migrations/rendering-ru-gender-v1.md).
Phase 2 source mapping and final results are documented in [`migrations/phase-2-inventory.md`](migrations/phase-2-inventory.md) and [`migrations/phase-2-report.md`](migrations/phase-2-report.md).

Additional rendering batches are documented in [`migrations/rendering-en-forms-v1.md`](migrations/rendering-en-forms-v1.md), [`migrations/rendering-es-digits-ordinals-v1.md`](migrations/rendering-es-digits-ordinals-v1.md), [`migrations/rendering-ru-morphology-v1.md`](migrations/rendering-ru-morphology-v1.md) and [`migrations/rendering-decimal-localization-v1.md`](migrations/rendering-decimal-localization-v1.md). The 13 ten-value foundation locale batches are mapped in [`migrations/foundation-count-words-v1.md`](migrations/foundation-count-words-v1.md), and the Chinese ordinal regression in [`migrations/ordinal-domain-zh-v1.md`](migrations/ordinal-domain-zh-v1.md). See [`migrations/retained-python-tests-v1.md`](migrations/retained-python-tests-v1.md) for retained contract and deferred-suite inventory. German cardinal agreement is a deliberately narrow development corpus: twelve explicit positive-one attributive gender/case cells, with broader compounds and other forms deferred.
