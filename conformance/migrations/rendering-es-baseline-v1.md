# Spanish baseline locale batch

Source: `tests/test_rendering.py::test_spanish_baseline_and_morphology`, nine exact rendering assertions. Each assertion is a separate stable case in `conformance/cases/es/baseline.toml`, with source function and assertion ordinal in `note`. Attributive cases preserve both `syntax` and `gender`; standalone cases explicitly inherit only the file's cardinal request defaults. Exact expected strings were copied unchanged.

The new `es` manifest entry requires the case file and all nine named IDs. Corpus records ran alongside the original function using `python -m pytest -q tests/test_conformance.py tests/test_rendering.py`: 119 passed before removing the old function. The locale is stable for these named obligations only; no exhaustive Spanish grammar profile or language-wide completeness claim is introduced.
