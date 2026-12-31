# German (`de`)

- Forms include cardinal, ordinal, digits, and year.
- Standalone cardinal `1` remains `eins`.
- Attributive cardinal `1` supports explicit masculine, feminine, or neuter gender and nominative, accusative, dative, or genitive case.
- The attributive profile is limited to positive integer `1`. Other values, missing gender or case, common gender, and unsupported cases are rejected.
- German ordinal gender behavior is unchanged. Attributive cardinal agreement does not apply to ordinals, compounds, decimals, fractions, or currency.

```python
from numeralform import render

render(1, locale="de", syntax="attributive", gender="feminine", case="nominative")
# "eine"
render(1, locale="de", syntax="attributive", gender="masculine", case="accusative")
# "einen"
```

The API returns only the numeral. The caller supplies context and combines it with nouns as needed. The twelve-cell portable agreement matrix is currently tracked as a development corpus obligation and is run explicitly by CI.
