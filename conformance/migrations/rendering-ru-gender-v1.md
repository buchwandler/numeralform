# Russian cardinal gender locale batch

Source: all seven assertions of `tests/test_rendering.py::test_russian_gender`. The corpus preserves each input, exact output and explicit feminine/neuter property where present in `conformance/cases/ru/cardinal-gender.toml`. Unspecified gender remains unspecified for the two default-form cases. The `ru` manifest entry requires the file and all seven IDs.

The original assertions and corpus cases passed together through `python -m pytest -q tests/test_conformance.py tests/test_rendering.py` (147 passed) before removal. These are scoped cardinal gender obligations; no complete Russian morphology profile is declared.
