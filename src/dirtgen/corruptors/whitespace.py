"""Whitespace, casing, and fake-null corruptors."""

from __future__ import annotations

from dirtgen.rng import DeterministicRNG

FAKE_NULLS = ("", "N/A", "n/a", "NULL", "null", "None", "-", "--", "TBD", "   ")


def mutate(value: str, column: str, level: int, rng: DeterministicRNG) -> tuple[str, str | None]:
    if not value:
        return value, None

    candidates: list[str] = ["trailing_space", "leading_space", "casing", "fake_null"]
    if " " in value:
        candidates.append("double_space")
    if level >= 2:
        candidates.extend(["tab_padding", "crlf_tail"])
    if level >= 3:
        candidates.append("nbsp")

    rule = rng.choice(candidates)

    if rule == "trailing_space":
        return value + (" " * rng.randint(1, 3)), rule
    if rule == "leading_space":
        return (" " * rng.randint(1, 2)) + value, rule
    if rule == "double_space":
        return value.replace(" ", "  ", 1), rule
    if rule == "casing":
        # Avoid breaking emails/dates too aggressively at low levels unless picked
        style = rng.choice(["upper", "lower", "title", "spongebob"])
        if style == "upper":
            return value.upper(), "casing_upper"
        if style == "lower":
            return value.lower(), "casing_lower"
        if style == "title":
            return value.title(), "casing_title"
        mutated = "".join(
            ch.upper() if i % 2 == 0 else ch.lower() for i, ch in enumerate(value)
        )
        return mutated, "casing_mixed"
    if rule == "fake_null":
        return rng.choice(FAKE_NULLS), "fake_null"
    if rule == "tab_padding":
        return f"\t{value}\t", "tab_padding"
    if rule == "crlf_tail":
        return f"{value}\r", "stray_cr"
    if rule == "nbsp":
        if " " in value:
            return value.replace(" ", "\u00a0", 1), "nbsp_replace"
        return value + "\u00a0", "nbsp_append"

    return value, None
