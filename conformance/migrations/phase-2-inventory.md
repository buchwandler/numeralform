# Phase 2 assertion inventory

## Baseline

- Branch: `phase-2-conformance`, created from `main` at `656efd50fc7b222120b12b73a995b0ae2388248b`.
- `python -m pip install -e '.[test]'`: passed.
- Standalone validator: passed.
- Pytest collection: 1,123 tests.
- Full default suite: 1,064 passed, 59 skipped.
- German development selection: 12 passed.
- Existing corpus: 269 unique cases, 22 stable locale families and one development family (`de`).

## Classification rules

Each exact `render` or `render_currency` string assertion is portable only when its complete effective request and reviewed literal are represented by a corpus record. Invariant-only assertions remain Python unless a schema predicate preserves the exact original strength. API metadata, coercion, inference, exception, packaging, registration, runtime-isolation, capability/domain and internal-renderer assertions stay in Python. Mixed tests are split by assertion, not removed as whole functions. Compatibility-wrapper outputs remain Python because they exercise the separate legacy API and compatibility semantics.

## Direct exact-output inventory

A static AST pass over every `tests/test_*.py` file found 413 direct exact render assertions. The counts below are assertion instances before deduplication. The AST pass does not infer values from runtime output. It expands literal pytest parameter rows, keeps source file/function/line, and preserves exact lexical strings and request options where statically explicit.

| Source module | Direct exact assertion instances | Classification |
| --- | ---: | --- |
| `test_compatibility.py` | 8 | Canonical `render` assertions are portable. Legacy `num2words` outputs and compatibility assertions remain Python. |
| `test_currency_api.py` | 14 | Canonical currency requests are portable. Request validation, support and result metadata remain Python. |
| `test_decimal_localization.py` | 2 | Two German exact decimal outputs are stable obligations. The Italian suffix is a separate invariant. |
| `test_english_regional.py` | 1 | Exact decimal output is portable and stable. |
| `test_german_agreement.py` | 3 | Exact text assertions share calls with API/metadata assertions. Twelve parametrized agreement rows are indirect through `realize().text` and need explicit mapping. |
| `test_regressions.py` | 228 | Mixed exact numeral/currency outputs, support/domain, rejection, compatibility and renderer-registration contracts. Split each source assertion. |
| `test_rendering.py` | 2 | Exact primitive input outputs are portable; API inference/metadata in the same suite remains Python. |
| `test_seed109_locale_regressions.py` | 143 | 142 unique exact requests and one identical request asserted twice. The 18 digit-by-digit exclusions are migrated as `not_equals` predicates, co-located with exact cases when requests overlap. |
| `test_spokenform_contract.py` | 12 | Exact cardinal, ordinal and digits records are portable; locale identity and NFC invariants remain Python. |

`phase-2-source-map.md` records all 413 direct source rows with full effective request, expected output, source function/line and a destination ID. They represent 397 unique effective request/output pairs: five reuse existing IDs and 392 add new IDs. Repeated source assertions point to the same destination. All mapped obligations are registered, and exact source-map parity passed. Indirect API, CLI and loop obligations are listed below.

## Additional exact output sources and mixed assertions

These are not direct `render(...) == literal` statements, so they are absent from the static source map above. The request and expected output are preserved here, or the destination ID refers to an existing TOML record whose effective request and output are canonical.

| Source assertion | Destination ID | Effective request | Expected output / disposition |
| --- | --- | --- | --- |
| `test_german_agreement.py::test_attributive_one_agrees_with_gender_and_case`, rows 1-12 | `de-one-masculine-nominative`, `de-one-feminine-nominative`, `de-one-neuter-nominative`, `de-one-masculine-accusative`, `de-one-feminine-accusative`, `de-one-neuter-accusative`, `de-one-masculine-dative`, `de-one-feminine-dative`, `de-one-neuter-dative`, `de-one-masculine-genitive`, `de-one-feminine-genitive`, `de-one-neuter-genitive` | `numeral`, `de`, integer `1`, cardinal, attributive, each ID's gender and case | `ein`, `eine`, `ein`, `einen`, `eine`, `ein`, `einem`, `einer`, `einem`, `eines`, `einer`, `eines`. Existing development corpus data. Keep the current default Python API/metadata assertions until an equivalent default obligation is established. |
| `test_german_agreement.py::test_structured_and_keyword_api_render_attributive_one`, masculine/nominative keyword render | `de-one-masculine-nominative` | `numeral`, `de`, integer `1`, cardinal, attributive, masculine, nominative | `ein`. Existing development corpus data; preserve the default API-path check while replacing the duplicated expected literal with the corpus record. |
| `test_german_agreement.py::test_structured_and_keyword_api_render_attributive_one`, `realize(request).text` | `de-one-feminine-nominative` | `numeral`, `de`, integer `1`, cardinal, attributive, feminine, nominative | `eine`. API-path assertion, same case as the development corpus. |
| `test_rendering.py::test_exports_and_request_result`, `result.text` | `p2-es-mx-cardinal-21-masculine-attributive` | `numeral`, `es-MX`, integer `21`, cardinal, attributive, masculine | `veintiún`. Result locale and metadata assertions stay Python. |
| `test_currency_api.py::test_money_amount_preserves_embedded_currency`, `render_currency(amount)` | `p2-en-currency-usd-1-50` | `currency`, `en`, decimal `1.50`, `USD` from `MoneyAmount` | `one dollar and fifty cents`. Currency normalization and result metadata assertions stay Python. |
| `test_currency_api.py::test_currency_request_validates_omit_zero_minor_and_preserves_default`, `realize_currency(request).text` | `p2-en-currency-1-b810cde458` | `currency`, `en`, integer `1`, USD, `omit_zero_minor=true` | `one dollar`. Request/result metadata stays Python. |
| `test_coverage_paths.py::test_cli_german_ordinal_gender`, CLI text | `p2-de-ordinal-2-8420a46dbb` | `numeral`, `de`, integer `2`, ordinal, masculine, standalone | `zweiter` plus CLI newline. CLI routing remains Python. |
| `test_coverage_paths.py::test_cli_german_attributive_cardinal_agreement`, CLI text | `de-one-feminine-dative` | `numeral`, `de`, integer `1`, cardinal, attributive, feminine, dative | `einer` plus CLI newline. CLI routing remains Python. |
| `test_coverage_paths.py::test_public_request_and_registry_error_paths`, `render_request(request)` | `en-baseline-1` | `numeral`, `en`, integer `1`, cardinal | `one`. The public request wrapper expectation uses the corpus fixture; exception paths remain Python. |
| `test_regressions.py::test_seed_107_russian_accusative_cardinals_preserve_cardinal_forms`, rows 1-5 | `p2-ru-cardinal-accusative-0`, `p2-ru-cardinal-accusative-11`, `p2-ru-cardinal-accusative-19`, `p2-ru-cardinal-accusative-112`, `p2-ru-cardinal-accusative-119` | `numeral`, `ru`, integer inputs `0`, `11`, `19`, `112`, `119`, cardinal, accusative, masculine, animate | `ноль`, `одиннадцать`, `девятнадцать`, `сто двенадцать`, `сто девятнадцать` |
| `test_regressions.py::test_seed_107_russian_ordinal_accusative_tracks_animacy`, rows 1-8 | `p2-ru-ordinal-accusative-20-inanimate`, `p2-ru-ordinal-accusative-20-animate`, `p2-ru-ordinal-accusative-30-inanimate`, `p2-ru-ordinal-accusative-30-animate`, `p2-ru-ordinal-accusative-100-inanimate`, `p2-ru-ordinal-accusative-100-animate`, `p2-ru-ordinal-accusative-1000-inanimate`, `p2-ru-ordinal-accusative-1000-animate` | `numeral`, `ru`, ordinal integer inputs `20`, `30`, `100`, `1000`, accusative, masculine, each animacy in ID | `двадцатый`, `двадцатого`, `тридцатый`, `тридцатого`, `сотый`, `сотого`, `тысячный`, `тысячного` |
| `test_german_agreement.py::test_structured_and_keyword_api_render_attributive_one`, sentence composition | No single case; references `de-one-feminine-nominative` and `de-one-masculine-nominative` | Two `de` cardinal attributive requests for integer `1`, feminine/nominative and masculine/nominative | Retain as a Python API composition assertion, deriving the surfaces from the two corpus records rather than duplicating canonical strings. |

## Explicit non-exact predicates

The suffix, prefix, substring, and forbidden-token checks listed below remain invariant candidates, not exact outputs. Preserve their original predicate strength and migrate only where the schema has matching semantics. The 18 digit-by-digit exclusions are mapped to `not_equals` predicates in the source map. Internal registry/renderer-selection assertions remain Python contracts.

- `test_decimal_localization.py::test_canonical_decimal_keeps_visible_trailing_zero`: `endswith("cinque zero")`.
- `test_currency_api.py::test_currency_scale_behavior_for_zero_and_three_decimal_currencies`: two `endswith("one fils")` assertions for KWD and BHD.
- `test_currency_api.py::test_german_chf_uses_native_terminology`: excludes `"Swiss"`, requires `"Schweizer Franken"` and `"Rappen"`.
- `test_regressions.py::test_currency_locale_morphology_and_joining`: source lines 302-320, substring and suffix checks for ru/es/cs/th/de/fr currency rendering.
- `test_regressions.py::test_01_todo_runtime_examples`: source lines 523-536, Finnish/Indian currency suffixes, Italian cardinal prefix and forbidden substring, and Russian decimal suffix.
- `test_regressions.py::test_localized_currency_support_and_morphology`: source lines 555-556, Spanish and English currency substring checks; support assertions remain Python.
- `test_regressions.py::test_audited_currency_sign_gender_regional_and_attachment_fixes`: source lines 563, 577-578, prefix and substring currency checks; exact requests in the same function are in the direct source map.
- `test_regressions.py::test_audited_locale_grammar_fixes`: source line 620, Italian forbidden substring.
- `test_regressions.py::test_locale_year_policies_have_explicit_suffixes`: three dynamic suffix assertions.
- `test_seed109_locale_regressions.py::test_sparse_renderers_never_spell_cardinals_digit_by_digit`: migrated as 18 `not_equals` predicates; the source map records each assertion and destination. The renderer-selection contract below remains Python-only.
- `test_seed109_locale_regressions.py::test_no_registered_cardinal_spells_subgroups_digit_by_digit`: internal registry and renderer-selection contract.
- `test_decimal_policy_invariants.py::test_decimal_rendering_has_no_english_fallback_words`: dynamic reviewed-policy and lexical-renderer invariant; keep internal policy checks in Python.

## Source suites with no portable exact-output case data

| Source module | Classification |
| --- | --- |
| `test_api.py` | Public keyword surface, form inference, request validation, result metadata and equivalent option-container behavior. |
| `test_capabilities.py` | Registration, capability inventories, domain boundaries and truthy smoke rendering. |
| `test_check_artifact.py` | Build artifact/version checks. |
| `test_compat_hardening.py` | Legacy coercion, precision, option translation, compatibility helper and public entry-point contracts. |
| `test_conformance.py` | Executes corpus cases. |
| `test_conformance_adapter.py` | Exact lexical decoding, allowlisted adapter options, diagnostics, selection and empty-selection behavior. |
| `test_conformance_audit.py` | Positive AST detection, reviewed allowlist acceptance and current-suite audit checks. |
| `test_conformance_validation.py` | Manifest, schema, grammar, path, duplicate, lexical-form, completeness and validator CLI contracts. |
| `test_coverage_paths.py` | Internal renderer branch/error coverage and CLI/API routing remain Python. Exact CLI and `render_request` surface assertions use corpus-owned values; language-neutral generic renderer passthrough checks are reviewed by the AST audit. |
| `test_decimal_policy_invariants.py` | Dynamic policy coverage, English-word rejection and internal fallback-renderer contracts. |
| `test_docs.py` | Documentation/API inventory synchronization. |
| `test_new_spokenform_foundation_locales.py` | Broad support/domain smoke checks and NFC invariant, not canonical output expectations. |
| `test_ordinal_domain_contract.py` | Domain completeness, boundaries, support agreement, renderer-fixture and rejection contracts. |
| `test_runtime_isolation.py` | Import-time dependency isolation. |
| `test_versioning.py` | Source version fallback. |

## Portable predicate inventory
### Documented retention decisions
- `test_decimal_localization.py::test_canonical_decimal_keeps_visible_trailing_zero` asserts only an output suffix. A full expected output would strengthen it, so it remains Python unless an additive suffix predicate is implemented.
- Currency tests contain `endswith`, `startswith`, and `in` assertions. These are not exact outputs. Preserve the original predicate strength; migrate only with an explicitly specified, mutually exclusive portable predicate.
- `test_regressions.py::test_locale_year_policies_have_explicit_suffixes` is a suffix invariant, not an exact output.
- `test_seed109_locale_regressions.py::test_sparse_renderers_never_spell_cardinals_digit_by_digit` is migrated with 18 exact `not_equals` predicates derived from the source locale digit data. `test_no_registered_cardinal_spells_subgroups_digit_by_digit` depends on internal registry/renderer selection and remains Python-only.
- The indirect `realize().text`, CLI and loop assertions omitted from the direct-call count are enumerated in `Additional exact output sources and mixed assertions` with their destination ID or explicit Python-contract retention.
- German stable decimal and experimental agreement obligations require file-level maturity support. No Python assertion may be deleted until its replacement has the same default or opt-in execution obligation.

## Completion and final corpus counts

The inventory is complete. All 413 direct exact render assertions, the listed indirect output obligations and 18 seed109 digit-by-digit predicates are accounted for. Portable expected strings and supported predicates are in the corpus; API, metadata, runtime, registry and internal-renderer contracts remain in Python with documented reasons.
The 400 added IDs reconcile as 392 new direct-source-map IDs, two additional exact-output cases (`MoneyAmount` and the es-MX result API), and six predicate-only cases carrying the 18 `not_equals` assertions.

The corpus grew from 269 records (257 stable, 12 development) to 669 records (657 stable, 12 development). Manifest locale maturity changed from 22 stable and one development locale family to 22 stable and 38 development locale families. The table compares record counts by operation/form and maturity.

| Operation/form | Baseline stable | Baseline development | Final stable | Final development |
| --- | ---: | ---: | ---: | ---: |
| `currency/CHF` | 0 | 0 | 1 | 0 |
| `currency/EUR` | 0 | 0 | 6 | 0 |
| `currency/GBP` | 2 | 0 | 6 | 0 |
| `currency/JPY` | 0 | 0 | 4 | 0 |
| `currency/KRW` | 0 | 0 | 1 | 0 |
| `currency/MNT` | 0 | 0 | 1 | 0 |
| `currency/MXN` | 0 | 0 | 2 | 0 |
| `currency/NOK` | 0 | 0 | 1 | 0 |
| `currency/RUB` | 0 | 0 | 1 | 0 |
| `currency/USD` | 4 | 0 | 12 | 0 |
| `currency/VND` | 0 | 0 | 2 | 0 |
| `numeral/cardinal` | 204 | 12 | 403 | 12 |
| `numeral/decimal` | 18 | 0 | 38 | 0 |
| `numeral/digits` | 2 | 0 | 9 | 0 |
| `numeral/fraction` | 1 | 0 | 2 | 0 |
| `numeral/ordinal` | 14 | 0 | 117 | 0 |
| `numeral/ordinal_num` | 0 | 0 | 22 | 0 |
| `numeral/year` | 12 | 0 | 29 | 0 |
