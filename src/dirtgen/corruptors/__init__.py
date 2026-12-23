"""Registry of cell-level and structural corruptors."""

from __future__ import annotations

from collections.abc import Callable

from dirtgen.corruptors import dates, encoding, numbers, structural, unicode, whitespace
from dirtgen.rng import DeterministicRNG

CellCorruptor = Callable[[str, str, int, DeterministicRNG], tuple[str, str | None]]

CELL_CORRUPTORS: dict[str, CellCorruptor] = {
    "whitespace": whitespace.mutate,
    "unicode": unicode.mutate,
    "dates": dates.mutate,
    "numbers": numbers.mutate,
    "encoding": encoding.mutate,
}

ALL_CORRUPTOR_NAMES: tuple[str, ...] = (*CELL_CORRUPTORS.keys(), "structural")

__all__ = [
    "ALL_CORRUPTOR_NAMES",
    "CELL_CORRUPTORS",
    "CellCorruptor",
    "structural",
]
