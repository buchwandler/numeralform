"""Internal renderer-selection invariant not represented by portable cases."""

from __future__ import annotations

from numeralform import render


def test_no_registered_cardinal_spells_subgroups_digit_by_digit():
    from numeralform.registry import registered_locales, resolve
    from numeralform.renderers._fixtures import CARDINALS
    from numeralform.renderers._shared import (
        LexicalRenderer,
        contiguous_integer_domain,
    )

    checked = 0
    for locale in registered_locales():
        renderer = resolve(locale)
        target = getattr(renderer, "_delegate", renderer)
        if not isinstance(target, LexicalRenderer):
            continue
        if locale not in CARDINALS:
            continue
        block = contiguous_integer_domain(CARDINALS[locale])
        # Sparse tables are owned by dedicated per-locale conformance cases.
        if block is None or block[1] < 100:
            continue
        digits = target.data.digits
        for value in (42, 76, 99):
            text = render(value, locale=locale, form="cardinal")
            spelled = target.data.compound.join(digits[int(d)] for d in str(value))
            assert text != spelled, (locale, value, text)
            checked += 1
    assert checked > 0
