# Dirtgen

### Generate dirty data. Build better pipelines.

Dirtgen is a lightweight Python CLI that generates realistically messy datasets to test data parsers, cleaning tools, and data pipelines.

## Why Dirtgen?

Real-world data is rarely clean. It contains missing values, inconsistent dates, duplicate rows, invisible characters, broken formatting, and unexpected numbers.

Dirtgen lets you simulate these problems before they break your production pipeline.

## Features

- Generate realistic customer, invoice, and e-commerce datasets.
- Corrupt your existing datasets.
- Export CSV, TSV, and JSONL files.
- Choose from five levels of data corruption.
- Reproduce datasets using deterministic seeds.
- Preview changes before exporting.
- Generate a manifest of applied mutations.
- Zero third-party runtime dependencies.

## Installation

Requires Python 3.10 or higher.

```bash
git clone https://github.com/c0ldstart/dirtgen.git
cd dirtgen
pip install -e .
```

## Quick Start

Generate a messy customer dataset:

```bash
dirtgen --preset customers --rows 1000 --chaos 3 -o dirty.csv
```

Corrupt an existing dataset:

```bash
dirtgen --in clean.csv --chaos 4 -o dirty.csv
```

Generate reproducible data:

```bash
dirtgen --preset invoices --rows 500 --seed 42 -o invoices.csv
```

Preview mutations:

```bash
dirtgen --preset customers --chaos 5 --preview
```

## What Does Dirty Data Look Like?

| Clean value | Corrupted value |
|---|---|
| `00412` | `412` |
| `2026-04-09` | `09/04/26` |
| `1500.50` | `₹1,500.50` |
| `Café` | `CafÃ©` |
| `Active` | `N/A` |

Dirtgen simulates the annoying data problems that clean test datasets often miss.

## Chaos Levels

| Level | Name | Description |
|---|---|---|
| 1 | Intern | Basic formatting issues |
| 2 | Spreadsheet | Mixed numbers, dates, and whitespace |
| 3 | Legacy Export | Invisible characters and duplicate rows |
| 4 | Mojibake | Encoding issues and malformed values |
| 5 | Hostile | Missing, extra, and shifted columns |

Higher levels generally introduce more frequent and disruptive corruption.

## Mutation Manifest

Generate a JSON report containing the mutations applied to your dataset:

```bash
dirtgen --preset customers --rows 100 --seed 42 --manifest report.json -o dirty.csv
```

The manifest records mutation types, original values, corrupted values, and row references.
Row references are zero-based indices into the output data, excluding the header.
Cell mutations describe the cell-corruption step; later structural changes can
move or remove those values. Near-duplicate records refer to the source row
index in their `original` field.

The manifest includes `output_format` and file flags for that format. CSV and
TSV can include a UTF-8 BOM and mixed record endings; JSONL uses UTF-8 without
a BOM and LF endings. JSONL omits missing trailing fields, preserves empty
strings, and uses available `_extra_N` keys for extra cells. In Python, pass
the intended format to `result.build_manifest(fmt="jsonl")` (defaults to CSV).

### File safety

Use different paths for the input, dirty output, and mutation manifest. Dirtgen
rejects conflicting paths, including aliases to the same existing file, before
writing anything. File read and write errors are reported with exit code `2`.
Existing output and manifest files at distinct paths can still be overwritten.

## Available Options

| Option | Purpose |
|---|---|
| `--preset` | Choose a built-in dataset |
| `--in` | Import an existing dataset |
| `--rows` | Number of generated rows |
| `--chaos` | Corruption level from 1 to 5 |
| `--seed` | Reproduce a generation run |
| `--only` | Select specific corruptors |
| `--rate` | Control cell mutation probability |
| `--format` | Select output format |
| `--manifest` | Export a mutation report |
| `--preview` | Preview mutations |
| `--list` | List available options |
| `-o` | Output file path |

## Python Usage

Dirtgen can also be used directly in Python projects.

```python
from dirtgen import generate

result = generate(
    preset="customers",
    rows=100,
    chaos=3,
    seed=42
)

print(result.rows)
```

## Who Is It For?

- Data engineers testing ETL pipelines
- Developers building data parsers
- QA engineers testing edge cases
- ML engineers validating datasets

## Testing

```bash
python -m unittest discover -s tests -v
```

## Contributing

Contributions, bug reports, and new corruption ideas are welcome.
See [CONTRIBUTING](CONTRIBUTING.md)

## License

Released under the [MIT License](LICENSE).

---

*Because production data never looks like your test data.*
