"""CSV, TSV, and JSONL file readers/writers with BOM and mixed line-ending support."""

from __future__ import annotations

import csv
import io as stdlib_io
import json
from pathlib import Path

from dirtgen.models import CorruptionResult


def read_table(path: str | Path) -> tuple[list[str], list[list[str]]]:
    """Read a CSV, TSV, or JSONL file into (headers, rows)."""
    file_path = Path(path)
    suffix = file_path.suffix.lower()

    if suffix in (".jsonl", ".ndjson"):
        records: list[dict] = []
        headers: list[str] = []
        with file_path.open("r", encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                records.append(obj)
                for key in obj:
                    if key not in headers:
                        headers.append(key)
        rows = [["" if rec.get(h) is None else str(rec.get(h)) for h in headers] for rec in records]
        return headers, rows

    delimiter = "\t" if suffix == ".tsv" else ","
    with file_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=delimiter)
        all_rows = list(reader)

    if not all_rows:
        return [], []
    return all_rows[0], all_rows[1:]


def render_delimited(result: CorruptionResult, delimiter: str = ",") -> str:
    """Serialize CorruptionResult to CSV/TSV string with optional BOM and mixed EOLs."""
    buf = stdlib_io.StringIO()
    writer = csv.writer(buf, delimiter=delimiter, lineterminator="\n")
    writer.writerow(result.headers)
    writer.writerows(result.rows)
    text = buf.getvalue()

    if result.mixed_line_endings:
        lines = text.split("\n")
        rebuilt: list[str] = []
        for idx, line in enumerate(lines[:-1]):
            rebuilt.append(line + ("\r\n" if idx % 2 == 0 else "\n"))
        text = "".join(rebuilt) + lines[-1]

    if result.add_bom:
        text = "\ufeff" + text

    return text


def render_jsonl(result: CorruptionResult) -> str:
    """Serialize CorruptionResult as JSON Lines."""
    lines: list[str] = []
    headers = result.headers
    for row in result.rows:
        obj: dict[str, str] = {}
        for i, h in enumerate(headers):
            obj[h] = row[i] if i < len(row) else ""
        if len(row) > len(headers):
            for extra_i in range(len(headers), len(row)):
                obj[f"_extra_{extra_i - len(headers) + 1}"] = row[extra_i]
        lines.append(json.dumps(obj, ensure_ascii=False))
    return "\n".join(lines) + ("\n" if lines else "")


def write_output(result: CorruptionResult, path: str | Path | None, fmt: str = "csv") -> str:
    """Write output to disk (or return string when path is None)."""
    chosen_fmt = fmt.lower()
    if chosen_fmt == "auto" and path is not None:
        suffix = Path(path).suffix.lower()
        if suffix in (".jsonl", ".ndjson"):
            chosen_fmt = "jsonl"
        elif suffix == ".tsv":
            chosen_fmt = "tsv"
        else:
            chosen_fmt = "csv"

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


def write_manifest(result: CorruptionResult, path: str | Path) -> None:
    """Write ground-truth mutation manifest JSON."""
    manifest_path = Path(path)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(result.build_manifest(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
