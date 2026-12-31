# Decimal localization locale batch

Source: exact-output rows from `tests/test_decimal_localization.py` across French, Italian, Portuguese, Swedish, Japanese and Chinese. Seventeen exact assertions moved to six locale-specific files: regional decimal fallback, sign-sensitive decimal output, the no-space script decimal forms, and Chinese regional cardinal/year behavior. Every record note names its source function and expanded assertion ordinal. The `fr`, `it`, `ja` and `zh` manifest entries require their IDs; `pt` and `sv` extend their existing required sets.

The original assertions and corpus cases passed together in `python -m pytest -q tests/test_conformance.py tests/test_conformance_adapter.py tests/test_conformance_validation.py tests/test_decimal_localization.py`: 292 passed before removal.

Two German exact outputs remain in Python because the manifest currently treats all `de` cases as development while the existing decimal regressions must remain in the default suite. The Italian `endswith("cinque zero")` assertion remains as a partial-output invariant; it was not promoted to whole-string equality. These are deliberate preservation choices, not claimed migrations.
