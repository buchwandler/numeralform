# Russian decimal and morphology locale batch

Source: `tests/test_rendering.py::test_digits_and_precision` assertion 4, `test_unsupported_morphology_is_strict` assertion 2 and `test_reviewed_ordinal_boundaries` assertion 2. They are separate exact requests in `conformance/cases/ru/decimal-morphology.toml`: negative decimal preserving scale, cardinal genitive and ordinal 29.

The `ru` manifest requires the file and all three IDs. All source assertions ran beside the expanded corpus before the output assertions were removed: `python -m pytest -q tests/test_conformance.py tests/test_rendering.py` reported 141 passed. The Python test still owns the two unsupported-morphology exception contracts. This batch makes no claim that Russian morphology is complete.
