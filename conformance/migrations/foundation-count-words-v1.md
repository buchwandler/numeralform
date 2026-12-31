# Foundation locale count-word batches

Source: the 13 locale rows in `COUNT_WORDS` and the ten integer assertions expanded by `tests/test_new_spokenform_foundation_locales.py::test_reviewed_count_words`. Each output is an exact stable case with an explicit locale, integer input, cardinal form and source locale/ordinal note. Each locale has its own `cases/<locale>/count-words.toml` file and stable manifest entry with all ten IDs required.

| Locale    | Required IDs                       |   Count |
| --------- | ---------------------------------- | ------: |
| `bg`      | `bg-count-1` through `bg-count-10` |      10 |
| `el`      | `el-count-1` through `el-count-10` |      10 |
| `et`      | `et-count-1` through `et-count-10` |      10 |
| `eu`      | `eu-count-1` through `eu-count-10` |      10 |
| `ka`      | `ka-count-1` through `ka-count-10` |      10 |
| `ku`      | `ku-count-1` through `ku-count-10` |      10 |
| `lb`      | `lb-count-1` through `lb-count-10` |      10 |
| `ml`      | `ml-count-1` through `ml-count-10` |      10 |
| `mr`      | `mr-count-1` through `mr-count-10` |      10 |
| `ne`      | `ne-count-1` through `ne-count-10` |      10 |
| `sq`      | `sq-count-1` through `sq-count-10` |      10 |
| `sw`      | `sw-count-1` through `sw-count-10` |      10 |
| `ur`      | `ur-count-1` through `ur-count-10` |      10 |
| **Total** |                                    | **130** |

Before removing the parameterized Python expectation, all 130 corpus records and the original source table ran together with `python -m pytest -q tests/test_conformance.py tests/test_new_spokenform_foundation_locales.py`: 278 passed. The Python support/domain and NFC tests remain because they test runtime contracts beyond canonical output. Each stable status obligation is exactly the named ten-case set, not a claim that the locale is complete.
