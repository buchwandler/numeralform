# Swedish ordinal locale batch

Source: all ten rows of `tests/test_rendering.py::test_swedish_ordinal_teens`. Each exact integer/ordinal output is a stable case in `conformance/cases/sv/ordinal-teens.toml`, preserving source row order in notes. The `sv` manifest entry requires the file and all ten IDs.

The original assertions and corpus cases passed together through `python -m pytest -q tests/test_conformance.py tests/test_rendering.py` (147 passed) before removal. These ten teens are scoped regression obligations, not a complete Swedish ordinal profile.
