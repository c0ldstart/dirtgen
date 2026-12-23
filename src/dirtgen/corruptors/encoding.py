"""Encoding mojibake and quote-escaping corruptors."""

from __future__ import annotations

from dirtgen.rng import DeterministicRNG

MOJIBAKE_MAP = {
    "é": "Ã©",
    "á": "Ã¡",
    "ó": "Ã³",
    "ñ": "Ã±",
    "ü": "Ã¼",
    "₹": "â‚¹",
    "€": "â‚¬",
    "–": "â€“",
    "—": "â€”",
    "’": "â€™",
}

INJECT_MOJIBAKE = ("Ã©", "â€™", "ï»¿", "Â ")


def mutate(value: str, column: str, level: int, rng: DeterministicRNG) -> tuple[str, str | None]:
    if level < 3 or not value:
        return value, None

    candidates = ["mojibake_swap", "embedded_newline"]
    if level >= 4:
        candidates.extend(["stray_quote", "double_encoded"])

    rule = rng.choice(candidates)

    if rule == "mojibake_swap":
        for src, dst in MOJIBAKE_MAP.items():
            if src in value:
                return value.replace(src, dst, 1), "mojibake_utf8_latin1"
        artifact = rng.choice(INJECT_MOJIBAKE)
        return value + artifact, "mojibake_artifact"

    if rule == "embedded_newline":
        if " " in value:
            return value.replace(" ", "\n", 1), "embedded_newline"
        return f"{value}\n", "embedded_newline"

    if rule == "stray_quote":
        return f'"{value}', "unbalanced_quote"

    if rule == "double_encoded":
        # Simulate UTF-8 bytes misread as latin-1 and saved back as UTF-8
        try:
            corrupted = value.encode("utf-8").decode("latin-1")
            if corrupted != value:
                return corrupted, "double_utf8_latin1"
        except UnicodeError:
            pass
        return value + "Ã©", "mojibake_artifact"

    return value, None
