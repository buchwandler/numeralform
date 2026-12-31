# English forms and precision locale batch

Source: four assertions in `tests/test_rendering.py::test_forms` and two in `test_digits_and_precision`. They are recorded as exact ordinal, year, fraction, digits and decimal cases in `conformance/cases/en/forms.toml` and `digits-decimals.toml`. Inputs preserve their lexical kinds, including `2/3`, leading-zero digits and decimal scale `1.200`.

The British-and 105 request already exists in the English regional pilot. Its second source remains as `en-form-style-british-and-105` with the same exact output and a shared `migration-duplicate` note naming both source locations. No request was silently deduplicated.

The English manifest requires both files and all six new case IDs in those files (six source assertions, including the duplicate mapping). All source assertions ran alongside the expanded corpus before removal: `python -m pytest -q tests/test_conformance.py tests/test_rendering.py` reported 141 passed. Public API default-form inference remains separately tested.
