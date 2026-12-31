# Python assertion inventory after locale batches

This inventory covers the touched rendering and foundation-locale test modules. Canonical string obligations migrated from those modules are listed in the batch maps linked by `conformance/README.md` and are removed only after old/new side-by-side runs.

## Retained API and behavior contracts

| Source | Retained assertion type | Reason |
|---|---|---|
| `tests/test_rendering.py::test_exports_and_request_result` | `realize()` result text and metadata | Verifies the public result object, resolved/requested locale, and form together. The corpus separately checks canonical rendering for the same language family. |
| `tests/test_rendering.py::test_primitive_convenience_inputs` | `Decimal` and `Fraction` values passed without explicit form | Verifies public Python input coercion and default-form inference. |
| `tests/test_decimal_localization.py::test_german_canonical_decimal_fallback_keeps_existing_spelling` and `test_german_decimal_sign_is_independent_of_integer_magnitude` | Two German exact decimal outputs | Kept in the default Python suite because all `de` corpus records are development maturity; moving them would stop default execution. |
| `tests/test_decimal_localization.py::test_canonical_decimal_keeps_visible_trailing_zero` | Output suffix invariant | It asserts a suffix, not a full exact output. Replacing it with a full string would strengthen the contract without source evidence. |
| `tests/test_rendering.py::test_locale_normalization_and_fallback` | Locale canonicalization, fallback and installed-locale inventory | Python locale API contract, not a linguistic output. |
| `tests/test_rendering.py::test_capabilities_are_truthful` | Forms, genders and cases returned by `capabilities()` | Metadata contract. |
| `tests/test_rendering.py::test_unsupported_morphology_is_strict` | Unsupported English/Spanish requests raise `UnsupportedMorphologyError` | Invalid-request exception contract. |
| `tests/test_rendering.py::test_supported_profiles_render_representative_values` | Runtime `supports()` and nonempty output across advertised profiles | Capability consistency and broad smoke coverage, not exact language policy. |
| `tests/test_new_spokenform_foundation_locales.py::test_foundation_numeric_contract` | Broad supported-domain, digits, decimal and nonempty-output checks | Runtime support and domain contracts; the exact count words are now corpus cases. |
| `tests/test_new_spokenform_foundation_locales.py::test_new_outputs_are_nfc` | Unicode normalization invariant | Normalization contract, independent of exact output examples. |

## Suites not changed by these batches

The following broad suites retain Python assertions: `tests/test_regressions.py`, `tests/test_seed109_locale_regressions.py`, `tests/test_spokenform_contract.py`, `tests/test_currency_api.py` and `tests/test_compatibility.py`. `tests/test_ordinal_domain_contract.py` moved one exact Chinese ordinal output; its domain, `supports()` and rejection assertions remain. These suites contain additional exact linguistic expectations not represented as migrated here. Compatibility, currency, domain and normalization portions remain valuable Python contracts and should be separated from their plain rendering expectations in later locale-specific batches rather than deleted wholesale.

The manifest and per-batch source maps make the migrated coverage explicit. They do not claim that every linguistic assertion in the repository has already moved to TOML.
