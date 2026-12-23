"""Invisible Unicode, homoglyph, and normalization corruptors."""

from __future__ import annotations

import unicodedata

from dirtgen.rng import DeterministicRNG

# Visually identical Cyrillic/Greek characters for Latin ASCII
HOMOGLYPHS: dict[str, str] = {
    "a": "\u0430",  # Cyrillic a
    "e": "\u0435",  # Cyrillic ie
    "o": "\u043e",  # Cyrillic o
    "p": "\u0440",  # Cyrillic er
    "c": "\u0441",  # Cyrillic es
    "x": "\u0445",  # Cyrillic ha
    "A": "\u0410",
    "E": "\u0415",
    "O": "\u041e",
    "C": "\u0421",
}

INVISIBLES = (
    ("\u200b", "zwsp"),       # Zero-width space
    ("\u200c", "zwnj"),       # Zero-width non-joiner
    ("\ufeff", "inline_bom"), # Mid-string BOM
)

EMOJI_NOISE = ("🙂", "✅", "⚠️", "🔥", "✨")


def mutate(value: str, column: str, level: int, rng: DeterministicRNG) -> tuple[str, str | None]:
    if level < 2 or len(value) < 2:
        return value, None

    candidates = ["zwsp"]
    if level >= 3:
        candidates.extend(["invisible", "nfd", "smart_quotes", "emoji_suffix"])
    if level >= 4:
        candidates.append("homoglyph")

    rule = rng.choice(candidates)

    if rule == "zwsp":
        idx = rng.randint(1, len(value) - 1)
        return value[:idx] + "\u200b" + value[idx:], "zero_width_space"

    if rule == "invisible":
        ch, label = rng.choice(INVISIBLES)
        idx = rng.randint(0, len(value))
        return value[:idx] + ch + value[idx:], label

    if rule == "nfd":
        decomposed = unicodedata.normalize("NFD", value)
        if decomposed != value:
            return decomposed, "nfd_decompose"
        # Add a stray combining acute accent on first vowel if ASCII
        for i, ch in enumerate(value):
            if ch.lower() in "aeiou":
                return value[: i + 1] + "\u0301" + value[i + 1 :], "combining_accent"
        return value + "\u200b", "zero_width_space"

    if rule == "smart_quotes":
        return f"\u201c{value}\u201d", "smart_quotes"

    if rule == "emoji_suffix":
        return f"{value} {rng.choice(EMOJI_NOISE)}", "emoji_noise"

    if rule == "homoglyph":
        positions = [i for i, ch in enumerate(value) if ch in HOMOGLYPHS]
        if positions:
            idx = rng.choice(positions)
            target = HOMOGLYPHS[value[idx]]
            return value[:idx] + target + value[idx + 1 :], "cyrillic_homoglyph"
        return value + "\u200b", "zero_width_space"

    return value, None
