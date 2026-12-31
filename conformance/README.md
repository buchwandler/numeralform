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

- `manifest.toml` lists every locale family, maturity, required and optional case files, and optional required test IDs.
- `schemas/` contains the authoritative Draft 2020-12 raw case, merged effective case, manifest, and grammar schemas. `cases.taplo.schema.json` is a Draft 4 editor projection only.
- `cases/<family>/` contains TOML files. Every case file must be listed in its locale manifest entry.
- `grammar/<locale>.toml` contains portable grammar declarations. It is intentionally partial unless `scope = "complete"` is explicit.
- `tooling/` contains validation, loading and the Python adapter.
- `migrations/` records source mapping when existing Python assertions move to the corpus.

`stable` means the listed corpus obligations are required and run by default. `development` means the data is validated, but absent required files or IDs are reported as gaps; execution is opt-in. `planned` declares future work and does not require execution. These statuses describe corpus maturity, not overall runtime locale maturity. No corpus-wide percentage claims linguistic completeness.

Unknown locale directories, unlisted files, path traversal, absolute paths and symlink escapes are errors. Stable required files and required IDs must exist. Optional files may be absent. All present files, including development and planned files, are structurally and semantically validated.

## Case format

A file contains an optional `[defaults]` table and a nonempty `[[test]]` array. The canonical record key is `test`. Each test requires `id`, `input` and `outputs`. IDs are globally unique lowercase ASCII slugs and are not generated from array position. Put `operation`, `input_kind` and `locale` explicitly on the test or in defaults. Numeral operations also require an effective `form`.

Defaults contain request properties only. Merge them shallowly; a test overrides a default. `features` replaces the whole mapping and is not deep-merged. There are no implicit filename-based defaults and TOML `null` is not used. If a migrated API call relied on inferred form, save its effective form in the corpus and keep an API inference test in Python.

### Request fields

| Field                                                       | Meaning                                                                                                                                                                                   |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `operation`                                                 | `numeral` or `currency`.                                                                                                                                                                  |
| `input_kind`                                                | `integer`, `decimal`, `digits` or `fraction`; independent of rendering form.                                                                                                              |
| `input`                                                     | Exact ASCII lexical value as a TOML string.                                                                                                                                               |
| `locale`                                                    | Explicit requested locale tag. Preserve region and script; do not replace it with a resolved fallback. Syntax is validated without asking the Python runtime which locales are installed. |
| `form`                                                      | Required for numeral: `cardinal`, `ordinal`, `ordinal_num`, `digits`, `decimal`, `fraction` or `year`. It is not a currency option.                                                       |
| `syntax`                                                    | Optional existing value: `standalone`, `attributive`, `substantive`, `ordinal-adjectival` or `counter`. Omission uses the existing API standalone default.                                |
| `gender`                                                    | `masculine`, `feminine`, `neuter` or `common`. Locale grammar can restrict it.                                                                                                            |
| `case`, `animacy`                                           | Nonempty canonical lowercase tokens; locale inventories validate declared scopes.                                                                                                         |
| `grammatical_number`, `noun_class`, `definiteness`, `state` | Optional existing morphology string properties.                                                                                                                                           |
| `style`                                                     | Optional nonempty locale-specific token. It is not globally enumerated.                                                                                                                   |
| `features`                                                  | Optional mapping of string names to strings, booleans or arrays of strings. The adapter converts arrays to tuples.                                                                        |
| `currency`                                                  | Uppercase three-letter code, required for currency requests. Runtime currency support is checked by executing the case.                                                                   |
| `cents`, `separator`, `omit_zero_minor`                     | Optional supported `render_currency` options. Do not send numeral-only fields to currency.                                                                                                |
| `outputs`                                                   | Nonempty unique array of exact accepted outputs.                                                                                                                                          |
| `note`                                                      | Optional explanation/source mapping; never passed to a renderer.                                                                                                                          |

The adapter explicitly allowlists numeral and currency arguments. It does not forward metadata or silently discard unknown options.

### Numeric lexical forms

- Integer: `^-?(0|[1-9][0-9]*)$`. Integer `-0` is rejected.
- Decimal: `^-?(0|[1-9][0-9]*)\.[0-9]+$`. No exponent or locale punctuation. Fractional zeroes are preserved.
- Digits: `^[0-9]+$`. Leading zeroes are significant.
- Fraction: `^-?(0|[1-9][0-9]*)/[1-9][0-9]*$`. Denominators are positive. Fraction components are preserved, not reduced.

The lexical string is decoded into an `int`, `Decimal`, `DigitSequence` or `FractionNumber`. No binary float, TOML numeric literal, boolean or date is accepted. `Decimal` keeps its written scale; the current runtime's signed-zero behavior remains governed by its existing model.

`input_kind` and form must be compatible. Integer input may use cardinal, ordinal, ordinal numeric, digits or year form. Decimal input uses decimal form, digits input uses digits form, and fraction input uses fraction form. Currency accepts integer or decimal input only.

### Exact outputs

A returned value conforms only when `actual in outputs` using exact Unicode string equality. Do not trim, normalize, case-fold, collapse spaces, remove punctuation or compare fuzzily. One output expresses a deterministic regression. Multiple outputs mean any one exact value is accepted; `render` still returns one string, not a list. Do not add a linguistically plausible alternative without approving that policy.

## Grammar profiles

A grammar file is a portable declaration, not a reflection of Python capabilities. A profile is scoped by `form` and `syntax`; use its declared feature inventories, `required` fields and optional integer domain. Profiles for the same locale must have unique form/syntax pairs. `exhaustive = true` means the declared profile is complete for its stated scope; explicit dimensions without an inventory are rejected. `scope = "partial"` leaves undeclared legacy scopes open and reports no claim of completeness. `scope = "complete"` makes requests outside declared profiles invalid.

The validator is runtime-independent. Compare grammar profiles with Python `capabilities()` and `supports()` separately in Python tests. Keep locale extensions in the existing model vocabulary; do not invent parallel grammar enums or prohibit unrelated legacy forms.

## Validation and diagnostics

The independent validator pipeline checks local schemas, manifest completeness, raw TOML, shallow defaults, effective requests, numeric lexemes, grammar constraints, duplicate IDs and duplicate requests. A duplicate request with conflicting outputs is an error. Identical request/output duplicates require a shared `migration-duplicate:` note, retained only when source mapping requires both records.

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
2. Add every file to `manifest.toml`; add named `required_ids` for specific coverage obligations. Do not infer request properties from paths.
3. Keep input strings exact and record the full effective request. Use multiple outputs only when each is an approved exact alternative.
4. Add or update a grammar profile only for its declared form/syntax scope. Do not infer runtime support or promote maturity from file presence.
5. Run the standalone validator, then the stable pytest suite. Use explicit development/locale flags when reviewing draft behavior.
6. For migrations, record source functions/locations and expanded assertion counts. Run old and new expectations together and compare exact outputs before removing redundant Python tests.
7. Keep API typing, metadata, exception, compatibility, runtime-isolation and invalid-input contracts as Python tests when they do not fit valid corpus cases.
8. Review normalized request types, alternatives, expected outputs and locale/currency options. Verify no runtime dependencies or benchmark fixtures entered the wheel.

Schema changes are versioned. Do not silently reinterpret v1 fields; create an additive or new schema version with migration guidance. Future non-Python adapters should consume the same exact strings and numeric semantics without Python expression data.

Source mappings are in [`migrations/en-regional-v1.md`](migrations/en-regional-v1.md), [`migrations/rendering-en-baseline-v1.md`](migrations/rendering-en-baseline-v1.md), [`migrations/rendering-es-baseline-v1.md`](migrations/rendering-es-baseline-v1.md), [`migrations/rendering-pt-tens-v1.md`](migrations/rendering-pt-tens-v1.md), [`migrations/rendering-sv-ordinal-v1.md`](migrations/rendering-sv-ordinal-v1.md) and [`migrations/rendering-ru-gender-v1.md`](migrations/rendering-ru-gender-v1.md).

Additional rendering batches are documented in [`migrations/rendering-en-forms-v1.md`](migrations/rendering-en-forms-v1.md), [`migrations/rendering-es-digits-ordinals-v1.md`](migrations/rendering-es-digits-ordinals-v1.md), [`migrations/rendering-ru-morphology-v1.md`](migrations/rendering-ru-morphology-v1.md) and [`migrations/rendering-decimal-localization-v1.md`](migrations/rendering-decimal-localization-v1.md). The 13 ten-value foundation locale batches are mapped in [`migrations/foundation-count-words-v1.md`](migrations/foundation-count-words-v1.md), and the Chinese ordinal regression in [`migrations/ordinal-domain-zh-v1.md`](migrations/ordinal-domain-zh-v1.md). See [`migrations/retained-python-tests-v1.md`](migrations/retained-python-tests-v1.md) for retained contract and deferred-suite inventory. German cardinal agreement is a deliberately narrow development corpus: twelve explicit positive-one attributive gender/case cells, with broader compounds and other forms deferred.
