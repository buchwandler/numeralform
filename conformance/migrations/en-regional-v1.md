# English regional pilot migration

The pilot is the six-function `tests/test_english_regional.py` inventory at baseline `cdfe65c589ec82a47642521e9b66cea9f3f97e3c`. The runner and the original tests passed together on the same renderer snapshot before redundant assertions were removed: 45 passed, covering all 39 corpus records and the six original test functions.

Every corpus record retains its source function and expanded assertion ordinal in `note`, except the intentional duplicate, which names both source locations. Results are exact strings copied from the original assertions. No expectation was widened.

| Source function | Expanded assertions | IDs | Count |
|---|---:|---|---:|
| `test_english_regional_cardinal_policy` | 1 through 7 | `en-cardinal-105`, `en-us-cardinal-105`, `en-gb-cardinal-105`, `en-us-cardinal-1001`, `en-gb-cardinal-1001`, `en-us-cardinal-40062400`, `en-gb-cardinal-40062400` | 7 |
| `test_english_regional_decimal_policy` | 1 through 4 | `en-us-decimal-98100-3`, `en-gb-decimal-98100-3`, `en-us-decimal-582378-922`, `en-gb-decimal-582378-922` | 4 |
| `test_english_regional_currency_policy` | 1 through 4 | `en-us-usd-531-84`, `en-gb-usd-531-84`, `en-us-gbp-928-11`, `en-gb-gbp-928-11` | 4 |
| `test_english_regional_boundaries_and_styles` | 1 through 14 | `en-gb-cardinal-100`, `en-gb-cardinal-110`, `en-gb-cardinal-1000`, `en-gb-cardinal-1100`, `en-gb-cardinal-1101`, `en-gb-cardinal-98100`, `en-gb-cardinal-1000001`, `en-us-cardinal-101`, `en-us-boundary-1001`, `en-us-cardinal-1000001`, `en-style-british-and-105`, `en-us-style-british-and-105`, `en-gb-style-default-105`, `en-gb-style-british-and-105` | 14 |
| `test_existing_english_regional_currency_behavior_is_not_changed` | 1 through 2 | `en-in-usd-531-84`, `en-ng-usd-531-84` | 2 |
| `test_english_year_regional_policy` | 1 through 8 | `en-year-1000`, `en-us-year-1000`, `en-gb-year-1000`, `en-us-year-2001`, `en-gb-year-2001`, `en-us-year-2009`, `en-gb-year-2009`, `en-gb-year-1001` | 8 |
| **Total** | | | **39** |

The en-US `1001` request intentionally occurs twice in the source. It remains as two records with distinct IDs, `en-us-cardinal-1001` and `en-us-boundary-1001`, and the same exact output. Both carry the same `migration-duplicate` note with source locations `test_english_regional_cardinal_policy:4` and `test_english_regional_boundaries_and_styles:9`.

Currency cases live in `conformance/cases/en/currency-regional.toml` so numeral-only defaults such as `form` cannot leak into the separate currency API. All other pilot cases are in `conformance/cases/en/regional.toml`. The adapter decodes decimals from their exact strings and passes only supported currency request options.

`tests/test_api.py::test_form_inference_and_explicit_conflict` remains as the API-level inference contract. The retained regional test also checks default decimal-form inference through the public `render` API; it is not part of the 39 migrated canonical-output assertions.
