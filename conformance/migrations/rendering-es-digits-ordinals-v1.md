# Spanish digits and ordinal locale batch

Source: `tests/test_rendering.py::test_digits_and_precision` assertion 2 and `test_reviewed_ordinal_boundaries` assertion 1. The source values became a leading-zero `digits` case and a 20th `ordinal` case, with exact copied outputs, in `conformance/cases/es/digits.toml` and `ordinal-boundaries.toml`.

The `es` manifest requires both files and both IDs. These requests ran beside their old assertions with the expanded corpus before removal: `python -m pytest -q tests/test_conformance.py tests/test_rendering.py` reported 141 passed. The manifest's stable status applies only to its named cases.
