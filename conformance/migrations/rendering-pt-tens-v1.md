# Portuguese tens locale batch

Source: `tests/test_rendering.py::test_portuguese_tens_boundaries`, six parameter rows with two exact rendering assertions each, for `pt-BR` and `pt-PT`. The twelve requests and outputs are in `conformance/cases/pt/tens-boundaries.toml`, with source parameter and region in each note. All outputs were copied unchanged.

The `pt` manifest entry requires the case file and all twelve named IDs. Old assertions and corpus cases passed together in `python -m pytest -q tests/test_conformance.py tests/test_rendering.py` (147 passed) before redundant assertions were removed. This is coverage of the listed tens boundaries, not a complete Portuguese profile.
