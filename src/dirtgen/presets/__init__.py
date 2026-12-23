"""Built-in clean schema presets."""

from __future__ import annotations

from collections.abc import Callable

from dirtgen.presets import customers, ecommerce, invoices
from dirtgen.rng import DeterministicRNG

PresetGenerator = Callable[[int, DeterministicRNG], tuple[list[str], list[list[str]]]]

PRESETS: dict[str, PresetGenerator] = {
    "customers": customers.generate,
    "invoices": invoices.generate,
    "ecommerce": ecommerce.generate,
}


def available_presets() -> tuple[str, ...]:
    return tuple(PRESETS.keys())


def generate_preset(name: str, rows: int, rng: DeterministicRNG) -> tuple[list[str], list[list[str]]]:
    if name not in PRESETS:
        valid = ", ".join(PRESETS.keys())
        raise ValueError(f"Unknown preset '{name}'. Available presets: {valid}")
    if rows < 0:
        raise ValueError("rows must be >= 0")
    return PRESETS[name](rows, rng)
