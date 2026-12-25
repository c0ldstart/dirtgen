"""CSV, TSV, and JSONL file readers/writers with BOM and mixed line-ending support."""

from __future__ import annotations

import csv
import io as stdlib_io
import json
from itertools import chain
from pathlib import Path

from dirtgen.models import CorruptionResult


def read_table(path: str | Path) -> tuple[list[str], list[list[str]]]:
    """Read a CSV, TSV, or JSONL file into (headers, rows)."""
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix not in (".csv", ".tsv", ".jsonl", ".ndjson"):
        raise ValueError(f"Unsupported input format: {suffix or '(no extension)'}")

    if suffix in (".jsonl", ".ndjson"):
        records: list[dict] = []
        headers: list[str] = []
        with file_path.open("r", encoding="utf-8-sig") as f:
            for line_number, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_number}: {exc.msg}") from exc
                if not isinstance(obj, dict):
                    raise ValueError(f"Expected a JSON object on line {line_number}")
                records.append(obj)
                for key in obj:
                    if key not in headers:
                        headers.append(key)
        if not records:
            raise ValueError("Input file is empty")
        rows = [["" if rec.get(h) is None else str(rec.get(h)) for h in headers] for rec in records]
        return headers, rows

    delimiter = "\t" if suffix == ".tsv" else ","
    with file_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=delimiter)
        all_rows = list(reader)

    if not all_rows:
        raise ValueError("Input file is empty")
    return all_rows[0], all_rows[1:]


def render_delimited(result: CorruptionResult, delimiter: str = ",") -> str:
    """Serialize CorruptionResult to CSV/TSV string with optional BOM and mixed EOLs."""
    buf = stdlib_io.StringIO()
    # Quote both CR and LF in cells, and change only record separators.
    writer = csv.writer(buf, delimiter=delimiter, lineterminator="\r\n")
    chunks = ["\ufeff"] if result.add_bom else []
    for idx, row in enumerate(chain([result.headers], result.rows)):
        buf.seek(0)
        buf.truncate(0)
        writer.writerow(row)
        ending = "\r\n" if result.mixed_line_endings and idx % 2 == 0 else "\n"
        chunks.append(buf.getvalue()[:-2] + ending)
    return "".join(chunks)


def render_jsonl(result: CorruptionResult) -> str:
    """Serialize CorruptionResult as JSON Lines."""
    if len(set(result.headers)) != len(result.headers):
        raise ValueError("Cannot export JSONL with duplicate column names")
    lines: list[str] = []
    headers = result.headers
    reserved = set(headers)
    for row in result.rows:
        obj = dict(zip(headers, row))
        if len(row) > len(headers):
            extra_i = 1
            for value in row[len(headers):]:
                while f"_extra_{extra_i}" in reserved:
                    extra_i += 1
                obj[f"_extra_{extra_i}"] = value
                extra_i += 1
        lines.append(json.dumps(obj, ensure_ascii=False))
    return "\n".join(lines) + ("\n" if lines else "")


def resolve_output_format(path: str | Path | None, fmt: str = "auto") -> str:
    """Resolve the format used by both the exporter and its manifest."""
    chosen_fmt = fmt.lower()
    if chosen_fmt == "auto" and path is not None:
        suffix = Path(path).suffix.lower()
        if suffix in (".jsonl", ".ndjson"):
            chosen_fmt = "jsonl"
        elif suffix == ".tsv":
            chosen_fmt = "tsv"
        else:
            chosen_fmt = "csv"
    if chosen_fmt == "auto":
        return "csv"
    if chosen_fmt not in ("csv", "tsv", "jsonl"):
        raise ValueError(f"Unknown output format: {fmt}")
    return chosen_fmt


def write_output(result: CorruptionResult, path: str | Path | None, fmt: str = "csv") -> str:
    """Write output to disk (or return string when path is None)."""
    chosen_fmt = resolve_output_format(path, fmt)

    if chosen_fmt == "jsonl":
        payload = render_jsonl(result)
    elif chosen_fmt == "tsv":
        payload = render_delimited(result, delimiter="\t")
    else:
        payload = render_delimited(result, delimiter=",")

    if path is not None:
        out_path = Path(path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(payload.encode("utf-8"))

    return payload


def write_manifest(result: CorruptionResult, path: str | Path, *, fmt: str = "csv", redact_values: bool = False) -> None:
    """Write ground-truth mutation manifest JSON."""
    manifest_path = Path(path)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(result.build_manifest(fmt=fmt, redact_values=redact_values), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
