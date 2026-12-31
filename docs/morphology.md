# Canonical morphology review boundaries

Numeralform keeps common morphology dimensions typed while allowing locale-specific
case identifiers. Case strings use lowercase English/UD-style names where a
shared inventory exists (`nominative`, `genitive`, `accusative`, `partitive`,
`inessive`, and so on); locale-specific extensions remain open strings and are
not coerced into the universal `Case` enum.

## Reviewed domains

- Russian cardinal/ordinal forms cover gender, case, animacy, grammatical number,
  and scale interactions in the reviewed regression matrix.
- Spanish attributive cardinal forms cover masculine apocopation and compound
  values in the reviewed regression matrix.
- Finnish cardinal, ordinal, and numeric-ordinal forms are reviewed for nominative
  singular values from 0 through 999,999,999,999. The broader fifteen-case
  implementation remains an experiment outside the reviewed nominative singular
  surface. Requests outside this domain are rejected rather than advertised.
- German attributive cardinal `1` covers explicit masculine, feminine, and neuter
  gender with nominative, accusative, dative, or genitive case. Values outside `1`
  and missing or unsupported morphology are rejected. German word ordinals support
  explicit masculine, feminine, and neuter gender agreement for standalone and
  ordinal-adjectival rendering from 0 through 999,999. Gender-only ordinal
  agreement uses the reviewed nominative singular strong endings (`-er`, `-e`,
  `-es`). Explicit case for ordinals, definiteness, and grammatical-number
  agreement remain unsupported. Ungendered German ordinals retain the broader
  legacy ordinal domain.

- Currency phrases are validated as a sibling subsystem: numeral realization
  and currency-noun agreement are separate contracts.

Capabilities describe this reviewed truth, not the intended future inventory.
New case or agreement support must add native-reviewed unit, teen, tens,
compound, hundred, thousand, and scale-boundary fixtures before widening a
profile.
