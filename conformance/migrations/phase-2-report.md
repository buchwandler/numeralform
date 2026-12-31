# Phase 2 conformance migration report

## Outcome

Phase 2 moved portable exact outputs and supported output predicates into the conformance corpus. Python tests retain API, metadata, compatibility, runtime, registry and internal-renderer contracts where TOML cannot represent the full obligation. Runtime linguistic implementation files were not changed.

The migration started on `phase-2-conformance` at `656efd50fc7b222120b12b73a995b0ae2388248b`. The direct source map covers 413 assertions and 397 unique request/output pairs. Five pairs reuse existing IDs and 392 add new source-map IDs. The 400 added corpus IDs reconcile as those 392 records, two indirect exact-output cases, and six predicate-only cases carrying all 18 `not_equals` assertions. The detailed source map, retained-contract reasons and operation/form maturity table are in [`phase-2-inventory.md`](phase-2-inventory.md).

## Corpus and maturity

| Measure                     | Baseline | Final |
| --------------------------- | -------: | ----: |
| Case records                |      269 |   669 |
| Stable case records         |      257 |   657 |
| Development case records    |       12 |    12 |
| Stable locale families      |       22 |    22 |
| Development locale families |        1 |    38 |

Stable cases execute by default. Development cases remain opt-in. The German development selection includes 65 records across stable and development maturity, including 12 development records.

## Verification

- `python -m conformance.tooling.validate`: 669 cases validated.
- `python -m pytest -q`: 1,190 passed, 59 skipped.
- `python -m pytest -q tests/test_conformance.py`: 657 passed.
- `python -m pytest -q tests/test_conformance.py --conformance-development --conformance-locale de`: 65 passed.
- `python -m conformance.tooling.audit_python_outputs`: passed with five exact, reasoned language-neutral allowlist entries.
- `ruff check .` and `ruff format --check .`: passed.
- `git diff --check` and `actionlint .github/workflows/ci.yml`: passed.
- `pre-commit run --all-files`: passed after the repository hooks formatted the touched Markdown and schema files.
- Source-map parity: 413 rows, 397 unique pairs, and 40 decimal rows matched corpus records.

Remote GitHub Actions was not run in this environment. The workflow change was checked locally with `actionlint` and the audit command.

## Commits

- `2b71baf` Add additive conformance maturity and predicate support.
- `89b75cb` Migrate phase 2 locale expectations and enforce audit.
