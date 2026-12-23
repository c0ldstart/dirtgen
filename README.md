# dirtgen

> Generate realistic cursed datasets that look like a client emailed them to you on a Friday at 4:58 PM.

Zero dependencies. Zero APIs. 100% deterministic with `--seed`. Optional ground-truth `--manifest` so you can actually *score* your data-cleaning pipeline.

## Why?

Clean faker data tests the happy path. Real spreadsheets have trailing non-breaking spaces, `09/04/26` mixed with `2026-04-09`, Excel-stripped leading zeros, Cyrillic homoglyphs hiding in IDs, and one stray newline inside a quoted field that ruins your afternoon.

## Install

Requires Python 3.10+. No third-party packages required.

```bash
# Run locally from source
pip install -e .

# Or run directly with no install
PYTHONPATH=src python3 -m dirtgen --preview
```

## Quick Start

```bash
# Generate 1,000 cursed customer rows reproducibly
dirtgen --preset customers --rows 1000 --chaos 3 --seed 42 -o dirty.csv

# Torture your own clean CSV, TSV, or JSONL file
dirtgen --in clean.csv --chaos 4 --only dates,unicode -o cursed.csv

# Emit a ground-truth manifest recording every exact mutation
dirtgen --preset invoices --rows 500 --chaos 3 --manifest report.json -o invoices.csv

# Show a visible before -> after diff (reveals <ZWSP>, <NBSP>, \r, \n)
dirtgen --preset customers --rows 10 --chaos 5 --seed 42 --preview

# List presets, corruptors, and chaos levels
dirtgen --list
```

## Chaos Levels

| Level | Label | What Breaks |
|---|---|---|
| `1` | `intern` | Inconsistent casing, trailing spaces, fake nulls (`N/A`, `null`, `-`) |
| `2` | `spreadsheet` | Mixed date formats, Excel serial dates, currency strings, stripped leading zeros, blank rows |
| `3` | `legacy-export` | Zero-width spaces (`\u200b`), NBSP (`\u00a0`), Excel formulas, mojibake, near-duplicate rows, UTF-8 BOM |
| `4` | `mojibake` | Cyrillic homoglyphs, impossible dates (`2026-02-30`), unbalanced quotes, double-encoded UTF-8, mixed CRLF/LF |
| `5` | `hostile` | Ragged column counts, dropped/extra columns, right-shifted cells |

## Python API

```python
from dirtgen import corrupt_rows, generate

# Preset mode
result = generate("invoices", rows=200, chaos=4, seed=42)
manifest = result.build_manifest()

# Bring your own data
custom = corrupt_rows(
    headers=["id", "name", "joined"],
    rows=[["00412", "Priya Nair", "2026-04-09"]],
    chaos=3,
    seed=42,
    only=["dates", "unicode"],
    rate=1.0,
)
```

## Architecture

- `src/dirtgen/corruptors/` — pure, composable mutation functions (no I/O)
- `src/dirtgen/presets/` — offline clean schema generators (`customers`, `invoices`, `ecommerce`)
- `src/dirtgen/engine.py` — deterministic RNG pipeline + ground-truth mutation recorder
- `src/dirtgen/io.py` — CSV/TSV/JSONL readers & writers with BOM and mixed line-ending support
- `src/dirtgen/cli.py` — thin `argparse` frontend

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT
