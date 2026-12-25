"""Core data structures for dirtgen."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class MutationRecord:
    """A single ground-truth record of an injected corruption."""

    row_index: int
    column: str
    corruptor: str
    rule: str
    level: int
    original: str
    mutated: str

    def to_dict(self, *, redact_values: bool = False) -> dict[str, Any]:
        return {
            "row": self.row_index,
            "column": self.column,
            "corruptor": self.corruptor,
            "rule": self.rule,
            "level": self.level,
            "original": "[REDACTED]" if redact_values else self.original,
            "mutated": "[REDACTED]" if redact_values else self.mutated,
        }


@dataclass
class CorruptionResult:
    """Output of a corruption run, pairing mutated rows with their ground truth."""

    headers: list[str]
    rows: list[list[str]]
    clean_rows: list[list[str]]
    mutations: list[MutationRecord] = field(default_factory=list)
    seed: int | None = None
    chaos_level: int = 3
    enabled_corruptors: list[str] = field(default_factory=list)
    add_bom: bool = False
    mixed_line_endings: bool = False
    column_rules: dict | None = None

    def build_manifest(self, *, fmt: str = "csv", redact_values: bool = False) -> dict[str, Any]:
        """Describe mutations and file flags for the selected output format."""
        if fmt not in ("csv", "tsv", "jsonl"):
            raise ValueError(f"Unknown output format: {fmt}")
        delimited = fmt in ("csv", "tsv")
        counts_by_corruptor: dict[str, int] = {}
        counts_by_rule: dict[str, int] = {}
        for m in self.mutations:
            counts_by_corruptor[m.corruptor] = counts_by_corruptor.get(m.corruptor, 0) + 1
            counts_by_rule[m.rule] = counts_by_rule.get(m.rule, 0) + 1
        return {
            "tool": "dirtgen",
            "version": "0.3.0",
            "seed": self.seed,
            "chaos_level": self.chaos_level,
            "enabled_corruptors": self.enabled_corruptors,
            "column_rules": self.column_rules,
            "headers": self.headers,
            "clean_row_count": len(self.clean_rows),
            "output_row_count": len(self.rows),
            "output_format": fmt,
            "values_redacted": redact_values,
            "total_mutations": len(self.mutations),
            "file_flags": {
                "utf8_bom": delimited and self.add_bom,
                "mixed_line_endings": delimited and self.mixed_line_endings and bool(self.rows),
            },
            "summary": {
                "by_corruptor": dict(sorted(counts_by_corruptor.items())),
                "by_rule": dict(sorted(counts_by_rule.items())),
            },
            "mutations": [m.to_dict(redact_values=redact_values) for m in self.mutations],
        }
