"""Numeric, currency, leading-zero, and Excel-formula corruptors."""

from __future__ import annotations

import re

from dirtgen.rng import DeterministicRNG

PLAIN_NUMBER_RE = re.compile(r"^-?\d+(?:\.\d+)?$")
LEADING_ZERO_ID_RE = re.compile(r"^0\d{2,}$")


def mutate(value: str, column: str, level: int, rng: DeterministicRNG) -> tuple[str, str | None]:
    stripped = value.strip()

    # Preserve chance to strip leading zeros on ID-like strings (classic Excel crime)
    if LEADING_ZERO_ID_RE.match(stripped):
        stripped_zero = stripped.lstrip("0") or "0"
        if stripped_zero != stripped:
            return stripped_zero, "strip_leading_zeros"

    if not PLAIN_NUMBER_RE.match(stripped):
        return value, None

    is_negative = stripped.startswith("-")
    num = float(stripped)
    has_decimal = "." in stripped

    candidates = ["thousands_comma", "currency_prefix"]
    if has_decimal:
        candidates.append("eu_decimal")
    if level >= 2:
        candidates.extend(["approx_tilde", "scientific", "trailing_minus_or_parens"])
    if level >= 3:
        candidates.append("excel_formula")
    if level >= 4:
        candidates.append("negative_flip")

    rule = rng.choice(candidates)

    if rule == "thousands_comma":
        if has_decimal:
            return f"{num:,.2f}", "num_thousands_comma"
        return f"{int(num):,}", "num_thousands_comma"

    if rule == "currency_prefix":
        symbol = rng.choice(["$", "₹", "€", "USD ", "INR "])
        if has_decimal:
            return f"{symbol}{abs(num):,.2f}", "num_currency_prefix"
        return f"{symbol}{abs(int(num)):,}", "num_currency_prefix"

    if rule == "eu_decimal":
        formatted = f"{num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return formatted, "num_eu_locale"

    if rule == "approx_tilde":
        return f"~{stripped}", "num_approx_prefix"

    if rule == "scientific":
        return f"{num:.2e}", "num_scientific"

    if rule == "trailing_minus_or_parens":
        if is_negative:
            return f"({abs(num):.2f})", "num_accounting_parens"
        return f"{stripped}-", "num_trailing_minus"

    if rule == "excel_formula":
        return f"=ROUND({stripped},2)" if has_decimal else f"={stripped}+0", "excel_formula"

    if rule == "negative_flip":
        if stripped.startswith("-"):
            return stripped[1:], "num_sign_flip"
        return f"-{stripped}", "num_sign_flip"

    return value, None
