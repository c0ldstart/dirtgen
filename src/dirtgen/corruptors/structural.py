"""Row-level structural corruptors (near-duplicates, ragged rows, shifted cells)."""

from __future__ import annotations

from dataclasses import replace

from dirtgen.models import MutationRecord
from dirtgen.rng import DeterministicRNG


def apply_structural(
    headers: list[str],
    rows: list[list[str]],
    level: int,
    rng: DeterministicRNG,
    mutations: list[MutationRecord],
) -> list[list[str]]:
    """Inject row-level structural failures and record them in mutations."""
    if level < 2 or not rows:
        return rows

    output: list[list[str]] = []
    num_cols = len(headers)
    cell_record_count = len(mutations)
    output_indices: list[int] = []

    for row_idx, row in enumerate(rows):
        output_indices.append(len(output))
        current = list(row)

        # Level 5: ragged column counts or shifted cells
        if level >= 5 and rng.chance(0.08) and num_cols >= 3 and current:
            mode = rng.choice(["truncate_col", "extra_col", "shift_right"])
            if mode == "truncate_col":
                dropped = current.pop()
                mutations.append(
                    MutationRecord(
                        row_index=len(output),
                        column=headers[-1],
                        corruptor="structural",
                        rule="dropped_column",
                        level=level,
                        original=dropped,
                        mutated="<MISSING>",
                    )
                )
            elif mode == "extra_col":
                current.append("EXTRA_GARBAGE")
                mutations.append(
                    MutationRecord(
                        row_index=len(output),
                        column="<EXTRA_COL>",
                        corruptor="structural",
                        rule="extra_column",
                        level=level,
                        original="",
                        mutated="EXTRA_GARBAGE",
                    )
                )
            elif mode == "shift_right":
                current = [""] + current[:-1]
                mutations.append(
                    MutationRecord(
                        row_index=len(output),
                        column=headers[0],
                        corruptor="structural",
                        rule="row_shifted_right",
                        level=level,
                        original=row[0],
                        mutated="",
                    )
                )

        output.append(current)

        # Level 3+: near-duplicate rows (same entity, subtle trailing noise)
        if level >= 3 and rng.chance(0.06) and row:
            dup = list(row)
            col_i = rng.randrange(0, len(dup))
            orig = dup[col_i]
            if "@" in orig:
                dup[col_i] = orig.upper()
            elif orig.startswith("0"):
                dup[col_i] = orig.lstrip("0") or "0"
            else:
                dup[col_i] = orig + " "
            dup_index = len(output)
            output.append(dup)
            mutations.append(
                MutationRecord(
                    row_index=dup_index,
                    column=headers[col_i] if col_i < len(headers) else "<EXTRA>",
                    corruptor="structural",
                    rule="near_duplicate_row",
                    level=level,
                    original=f"<duplicate of row {row_idx}>",
                    mutated=dup[col_i],
                )
            )

        # Level 2+: stray blank line inside CSV exports
        if level >= 2 and rng.chance(0.03):
            blank_index = len(output)
            output.append([""] * num_cols)
            mutations.append(
                MutationRecord(
                    row_index=blank_index,
                    column="<ROW>",
                    corruptor="structural",
                    rule="blank_row",
                    level=level,
                    original="",
                    mutated="<BLANK_ROW>",
                )
            )

    # Cell mutations were recorded against input indices before rows were inserted.
    for i in range(cell_record_count):
        mutation = mutations[i]
        mutations[i] = replace(mutation, row_index=output_indices[mutation.row_index])
    return output
