# English baseline locale batch

Source: `tests/test_rendering.py::test_english_baseline`, a 21-row parameterized exact-output table. Each row is stored as a separate stable case in `conformance/cases/en/baseline.toml` with explicit effective `locale = "en"`, integer input, cardinal form and a note linking back to the expanded parameter ordinal. The outputs were copied from the original table without normalization or retranslation.

The manifest lists `baseline.toml` as required and names all 21 IDs in `required_ids`. The corpus and original parameterized test ran together in the same process via `python -m pytest -q tests/test_conformance.py tests/test_rendering.py`: 119 passed. That check was recorded before the original function was removed.

The public API default-form inference assertion remains in Python. This batch only moves explicit canonical-output obligations; it does not change rendering or API behavior.
