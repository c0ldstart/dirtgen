"""Deterministic seeded random wrapper for reproducible chaos."""

from __future__ import annotations

import random


class DeterministicRNG:
    """Thin wrapper around random.Random with explicit seed tracking."""

    def __init__(self, seed: int | None = None) -> None:
        self.seed = seed
        self._rng = random.Random(seed)

    def chance(self, probability: float) -> bool:
        return self._rng.random() < probability

    def choice(self, seq):
        return self._rng.choice(seq)

    def randint(self, a: int, b: int) -> int:
        return self._rng.randint(a, b)

    def randrange(self, start: int, stop: int | None = None, step: int = 1) -> int:
        return self._rng.randrange(start, stop, step)

    def uniform(self, a: float, b: float) -> float:
        return self._rng.uniform(a, b)

    def shuffle(self, seq: list) -> None:
        self._rng.shuffle(seq)
