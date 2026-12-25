"""Thin command-line interface for dirtgen."""

from __future__ import annotations

import argparse
import sys
from itertools import combinations
from pathlib import Path

from dirtgen.engine import CHAOS_LABELS, available_corruptors, corrupt_rows, generate
from dirtgen.custom import generate_schema, load_columns
from dirtgen.io import read_table, resolve_output_format, write_manifest, write_output
from dirtgen.models import CorruptionResult
from dirtgen.presets import available_presets


def _escape_visible(text: str) -> str:
    """Show invisible Unicode and control chars visibly in terminal previews."""
    replacements = {
        "\u200b": "<ZWSP>",
        "\u200c": "<ZWNJ>",
        "\ufeff": "<BOM>",
        "\u00a0": "<NBSP>",
        "\r": "\\r",
        "\n": "\\n",
        "\t": "\\t",
    }
    out = text
    for raw, visible in replacements.items():
        out = out.replace(raw, visible)
    return out


def _render_preview(result: CorruptionResult, limit: int = 8, *, redact_values: bool = False) -> str:
    label = CHAOS_LABELS[result.chaos_level]
    lines = [
        f"dirtgen preview | chaos={result.chaos_level} ({label}) | "
        f"seed={result.seed} | mutations={len(result.mutations)}",
        "",
    ]
    shown = result.mutations[:limit]
    if not shown:
        lines.append("No mutations applied (try raising --chaos or --rate).")
        return "\n".join(lines)

    for m in shown:
        orig = "[REDACTED]" if redact_values else _escape_visible(m.original)
        mut = "[REDACTED]" if redact_values else _escape_visible(m.mutated)
        column = repr(m.column)
        lines.append(
            f"  row {m.row_index:>3} | {column:<14} | {m.rule:<22} | "
            f"{orig!r} -> {mut!r}"
        )
    if len(result.mutations) > limit:
        lines.append(f"  ... and {len(result.mutations) - limit} more mutation(s)")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dirtgen",
        description=(
            "Generate realistic cursed datasets that look like a client emailed "
            "them to you on a Friday at 4:58 PM. Zero dependencies, deterministic seeds."
        ),
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--preset",
        choices=available_presets(),
        default="customers",
        help="Built-in clean schema to generate and corrupt (default: customers).",
    )
    source.add_argument(
        "--in",
        dest="input_path",
        help="Path to an existing clean CSV, TSV, or JSONL file to torture.",
    )
    source.add_argument('--schema', help='JSON schema of column names and sample values.')
    parser.add_argument('--profile', help='JSON per-column corruption rules.')
    parser.add_argument(
        "--rows",
        type=int,
        default=50,
        help="Number of rows to generate in preset mode (default: 50).",
    )
    parser.add_argument(
        "--chaos",
        type=int,
        choices=sorted(CHAOS_LABELS.keys()),
        default=3,
        help="Chaos level 1 (intern) to 5 (hostile) (default: 3).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Seed for byte-identical reproducible output.",
    )
    parser.add_argument(
        "--only",
        default=None,
        help=f"Comma-separated corruptors to enable ({', '.join(available_corruptors())}).",
    )
    parser.add_argument(
        "--rate",
        type=float,
        default=None,
        help="Override per-cell mutation probability (0.0 to 1.0).",
    )
    parser.add_argument(
        "--format",
        dest="fmt",
        choices=("auto", "csv", "tsv", "jsonl"),
        default="auto",
        help="Output format (default: inferred from -o extension, else csv).",
    )
    parser.add_argument(
        "-o",
        "--out",
        dest="output_path",
        default=None,
        help="Output file path (prints to stdout if omitted).",
    )
    parser.add_argument(
        "--manifest",
        default=None,
        help="Write ground-truth mutation manifest JSON to this path.",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Print a readable before -> after diff of mutations instead of raw output.",
    )
    privacy = parser.add_mutually_exclusive_group()
    privacy.add_argument('--redact-values', dest='redact_values', action='store_true',
                         help='Hide original and mutated cell values in previews and manifests.')
    privacy.add_argument('--include-values', dest='redact_values', action='store_false',
                         help='Include cell values in previews and manifests; use only with shareable data.')
    parser.set_defaults(redact_values=None)
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available presets, corruptors, and chaos levels.",
    )
    return parser


def _validate_paths(input_path: str | None, output_path: str | None, manifest_path: str | None, schema_path: str | None = None, profile_path: str | None = None) -> None:
    """Reject conflicting paths before writing anything, including file aliases."""
    paths = []
    for label, path in (("--in", input_path), ("--out", output_path), ("--manifest", manifest_path), ('--schema', schema_path), ('--profile', profile_path)):
        if path is not None:
            try:
                paths.append((label, Path(path).resolve()))
            except RuntimeError as exc:
                raise ValueError(f"Cannot resolve {label} path: {path}") from exc

    for (left_label, left), (right_label, right) in combinations(paths, 2):
        if left_label not in ('--out', '--manifest') and right_label not in ('--out', '--manifest'):
            continue
        same = left == right
        if not same:
            try:
                same = left.samefile(right)
            except FileNotFoundError:
                # New destinations will not have a file identity yet.
                pass
        if same:
            raise ValueError(f"{left_label} and {right_label} refer to the same file: {left}")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list:
        print("Presets:    " + ", ".join(available_presets()))
        print("Corruptors: " + ", ".join(available_corruptors()))
        print("Chaos levels:")
        for lvl, name in CHAOS_LABELS.items():
            print(f"  {lvl}: {name}")
        return 0

    only = [s.strip() for s in args.only.split(",")] if args.only is not None else None
    redact_values = args.redact_values if args.redact_values is not None else bool(args.input_path or args.schema)

    try:
        _validate_paths(args.input_path, args.output_path, args.manifest, args.schema, args.profile)
        columns = load_columns(args.profile) if args.profile else None
        if args.input_path or args.schema:
            if args.input_path:
                headers, clean_rows = read_table(Path(args.input_path))
            else:
                headers, clean_rows = generate_schema(load_columns(args.schema), args.rows, args.seed)
            result = corrupt_rows(
                headers,
                clean_rows,
                chaos=args.chaos,
                seed=args.seed,
                only=only,
                rate=args.rate,
                columns=columns,
            )
        else:
            result = generate(
                preset=args.preset,
                rows=args.rows,
                chaos=args.chaos,
                seed=args.seed,
                only=only,
                rate=args.rate,
                columns=columns,
            )
        output_format = resolve_output_format(args.output_path, args.fmt)
        payload = ""
        if not args.preview or args.output_path:
            payload = write_output(result, args.output_path, fmt=output_format)
        if args.manifest:
            write_manifest(result, args.manifest, fmt=output_format, redact_values=redact_values)
    except (OSError, ValueError) as exc:
        print(f"dirtgen: error: {exc}", file=sys.stderr)
        return 2

    if args.preview:
        print(_render_preview(result, redact_values=redact_values))
        return 0

    if args.output_path is None:
        sys.stdout.write(payload)
    else:
        label = CHAOS_LABELS[result.chaos_level]
        msg = (
            f"wrote {len(result.rows)} rows ({len(result.mutations)} mutations, "
            f"chaos={result.chaos_level}:{label}) -> {args.output_path}"
        )
        if args.manifest:
            msg += f" (manifest -> {args.manifest})"
        print(msg)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
