"""Deterministic corruption pipeline engine."""

from __future__ import annotations

from collections.abc import Iterable

from dirtgen.corruptors import ALL_CORRUPTOR_NAMES, CELL_CORRUPTORS, structural
from dirtgen.models import CorruptionResult, MutationRecord
from dirtgen.presets import generate_preset
from dirtgen.rng import DeterministicRNG

CHAOS_LABELS: dict[int, str] = {
    1: "intern",
    2: "spreadsheet",
    3: "legacy-export",
    4: "mojibake",
    5: "hostile",
}

# Probability that any individual cell is touched at each chaos level
CELL_MUTATION_RATE: dict[int, float] = {
    1: 0.14,
    2: 0.24,
    3: 0.34,
    4: 0.44,
    5: 0.56,
}


def available_corruptors() -> tuple[str, ...]:
    return ALL_CORRUPTOR_NAMES


def _resolve_corruptors(only: Iterable[str] | None) -> list[str]:
    if only is None:
        return list(ALL_CORRUPTOR_NAMES)
    selected = [name.strip().lower() for name in only if name.strip()]
    if not selected:
        raise ValueError("Select at least one corruptor")
    unknown = [name for name in selected if name not in ALL_CORRUPTOR_NAMES]
    if unknown:
        valid = ", ".join(ALL_CORRUPTOR_NAMES)
        bad = ", ".join(unknown)
        raise ValueError(f"Unknown corruptor(s): {bad}. Available: {valid}")
    # Preserve deterministic order
    return [name for name in ALL_CORRUPTOR_NAMES if name in selected]


def corrupt_rows(
    headers: list[str],
    rows: list[list[str]],
    *,
    chaos: int = 3,
    seed: int | None = None,
    only: Iterable[str] | None = None,
    rate: float | None = None,
) -> CorruptionResult:
    """Apply deterministic corruptions to tabular rows and return ground truth."""
    if chaos not in CHAOS_LABELS:
        raise ValueError("chaos must be an integer between 1 and 5")

    enabled = _resolve_corruptors(only)
    active_cell = [name for name in enabled if name in CELL_CORRUPTORS]
    rng = DeterministicRNG(seed)
    if rate is not None and not 0.0 <= rate <= 1.0:
        raise ValueError("rate must be between 0.0 and 1.0")
    mutation_prob = CELL_MUTATION_RATE[chaos] if rate is None else rate

    clean_copy = [list(r) for r in rows]
    mutated_rows: list[list[str]] = []
    mutations: list[MutationRecord] = []

    for row_idx, row in enumerate(clean_copy):
        new_row = list(row)
        for col_idx, original in enumerate(new_row):
            if not active_cell or not rng.chance(mutation_prob):
                continue

            column_name = headers[col_idx] if col_idx < len(headers) else f"col_{col_idx}"
            # Shuffle candidate corruptors deterministically so the first applicable one fires
            order = list(active_cell)
            rng.shuffle(order)

            for name in order:
                mutated, rule = CELL_CORRUPTORS[name](original, column_name, chaos, rng)
                if rule is not None and mutated != original:
                    new_row[col_idx] = mutated
                    mutations.append(
                        MutationRecord(
                            row_index=row_idx,
                            column=column_name,
                            corruptor=name,
                            rule=rule,
                            level=chaos,
                            original=original,
                            mutated=mutated,
                        )
                    )
                    break

        mutated_rows.append(new_row)

    if "structural" in enabled:
        mutated_rows = structural.apply_structural(headers, mutated_rows, chaos, rng, mutations)

    add_bom = chaos >= 3 and "encoding" in enabled and rng.chance(0.5)
    mixed_eol = chaos >= 4 and "encoding" in enabled

    return CorruptionResult(
        headers=list(headers),
        rows=mutated_rows,
        clean_rows=clean_copy,
        mutations=mutations,
        seed=seed,
        chaos_level=chaos,
        enabled_corruptors=enabled,
        add_bom=add_bom,
        mixed_line_endings=mixed_eol,
    )


def generate(
    preset: str = "customers",
    rows: int = 100,
    *,
    chaos: int = 3,
    seed: int | None = None,
    only: Iterable[str] | None = None,
    rate: float | None = None,
) -> CorruptionResult:
    """Generate a clean preset dataset and corrupt it deterministically."""
    rng = DeterministicRNG(seed)
    headers, clean_rows = generate_preset(preset, rows, rng)
    return corrupt_rows(
        headers,
        clean_rows,
        chaos=chaos,
        seed=seed,
        only=only,
        rate=rate,
    )
