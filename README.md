# Dirtgen

[![CI](https://github.com/c0ldstart/dirtgen/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/c0ldstart/dirtgen/actions/workflows/ci.yml)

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

## Custom schemas and profiles

Create `schema.json` with sample values for each column:

```json
{"columns": {"id": ["001", "002"], "name": ["Alice", "Priya"]}}
```

Create `profile.json` to choose which columns to corrupt:

```json
{"columns": {"name": {"rate": 1.0, "only": ["whitespace"]}}}
```

```bash
dirtgen --schema schema.json --profile profile.json --rows 100 --seed 42 -o dirty.csv --manifest report.json
dirtgen --in clean.csv --profile profile.json --seed 42 -o dirty.csv
```

Schema values can be non-empty lists of strings, sampled with the seed, or
automatically generated fields. For example:

```json
{
  "columns": {
    "id": {"type": "id"},
    "name": {"type": "name"},
    "email": {"type": "email"},
    "joined": {"type": "date"},
    "age": {"type": "integer", "min": 18, "max": 80},
    "balance": {"type": "decimal"},
    "active": {"type": "boolean"},
    "plan": ["free", "pro"]
  }
}
```

Generated dates range from 2020 through 2026, decimal values from 0.00 to
1000.00, and integer bounds default to 0 and 1000. Generated email addresses
use `example.com`; fields are generated independently, so a name and email in
the same row are not linked. `id` starts at 1 and increments per row.

Profiles
can also be used with built-in presets. Only listed columns are changed; the
optional `rate` and `only` keys override the global `--rate` and `--only` for
that column. Structural and file-level encoding changes are disabled when a
profile is used. The manifest records the column rules.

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

### Privacy and security

For imported or custom-schema data, previews and mutation manifests redact
original and mutated values by default. Use `--include-values` when you need
the unredacted ground truth, or `--redact-values` to redact preset runs too.
The output dataset itself is unchanged and may still contain sensitive data.
Keep local datasets, credentials, schemas and reports out of Git. See
[SECURITY.md](SECURITY.md) for more details.
JSON files are ignored by default; only explicitly stage reviewed synthetic
examples if they belong in the repository.

## Available Options

| Option | Purpose |
|---|---|
| `--preset` | Choose a built-in dataset |
| `--in` | Import an existing dataset |
| `--schema` | Generate data from JSON sample values |
| `--profile` | Apply JSON per-column corruption rules |
| `--rows` | Number of generated rows |
| `--chaos` | Corruption level from 1 to 5 |
| `--seed` | Reproduce a generation run |
| `--only` | Select specific corruptors |
| `--rate` | Control cell mutation probability |
| `--format` | Select output format |
| `--manifest` | Export a mutation report |
| `--preview` | Preview mutations |
| `--redact-values` | Hide cell values in previews and manifests |
| `--include-values` | Explicitly include cell values in previews and manifests |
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

GitHub Actions builds the wheel, installs it, and runs the test suite on
Linux and Windows with Python 3.10–3.13 on pushes and pull requests to `main`.

Run tests locally after installing the package:

```bash
python -m unittest discover -s tests -v
```

## Contributing

Contributions, bug reports, and new corruption ideas are welcome.
See [CONTRIBUTING](CONTRIBUTING.md)

## License

Released under the [MIT License](LICENSE.md).

---

*Because production data never looks like your test data.*
