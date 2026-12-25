"""dirtgen: Realistic cursed dataset generator for testing parsers and pipelines."""

from dirtgen.engine import (
    CHAOS_LABELS,
    available_corruptors,
    corrupt_rows,
    generate,
)
from dirtgen.models import CorruptionResult, MutationRecord
from dirtgen.presets import available_presets, generate_preset

__version__ = "0.3.0"

__all__ = [
    "CHAOS_LABELS",
    "CorruptionResult",
    "MutationRecord",
    "__version__",
    "available_corruptors",
    "available_presets",
    "corrupt_rows",
    "generate",
    "generate_preset",
]
