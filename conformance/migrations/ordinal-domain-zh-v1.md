# Chinese ordinal-domain regression batch

Source: `tests/test_ordinal_domain_contract.py::test_known_previous_suffix_leakages`, the exact Chinese `1001` ordinal output. The corpus stores the requested locale, integer input, ordinal form and exact string in `conformance/cases/zh/ordinal-leakage.toml`; the `zh` manifest requires this ID.

The corpus case and the original assertion ran together with `tests/test_ordinal_domain_contract.py` and the validator/adapter suite: `python -m pytest -q tests/test_conformance.py tests/test_conformance_adapter.py tests/test_conformance_validation.py tests/test_ordinal_domain_contract.py` reported 462 passed, 59 skipped before the old output assertion was removed. Domain and supports/rejection checks remain Python contracts.
