"""Ambiguous date format and invalid-calendar corruptors."""

from __future__ import annotations

import datetime as dt
import re

from dirtgen.rng import DeterministicRNG

ISO_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
MONTH_ABBR = (
    "",
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
)


def _excel_serial(d: dt.date) -> int:
    # Excel 1900 epoch (includes the famous 1900 leap-year bug offset of 2 days)
    epoch = dt.date(1899, 12, 30)
    return (d - epoch).days


def mutate(value: str, column: str, level: int, rng: DeterministicRNG) -> tuple[str, str | None]:
    match = ISO_DATE_RE.match(value.strip())
    if not match:
        return value, None

    year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
    try:
        parsed = dt.date(year, month, day)
    except ValueError:
        return value, None

    candidates = ["dmy_slash", "mdy_slash", "month_text", "two_digit_year"]
    if level >= 2:
        candidates.extend(["dot_format", "excel_serial", "relative_word"])
    if level >= 4:
        candidates.extend(["impossible_date", "unix_timestamp"])

    rule = rng.choice(candidates)

    if rule == "dmy_slash":
        return f"{day:02d}/{month:02d}/{year:04d}", "date_dmy_slash"
    if rule == "mdy_slash":
        return f"{month:02d}/{day:02d}/{year:04d}", "date_mdy_slash"
    if rule == "month_text":
        return f"{MONTH_ABBR[month]} {day}, {year}", "date_month_text"
    if rule == "two_digit_year":
        return f"{day:02d}/{month:02d}/{year % 100:02d}", "date_two_digit_year"
    if rule == "dot_format":
        return f"{day:02d}.{month:02d}.{year:04d}", "date_dot_eu"
    if rule == "excel_serial":
        return str(_excel_serial(parsed)), "date_excel_serial"
    if rule == "relative_word":
        return rng.choice(["yesterday", "last Tuesday", "TBD", "pending"]), "date_relative_word"
    if rule == "impossible_date":
        return rng.choice([f"{year}-02-30", f"{year}-13-01", "0000-00-00"]), "date_impossible"
    if rule == "unix_timestamp":
        ts = int(dt.datetime(year, month, day, tzinfo=dt.timezone.utc).timestamp())
        return str(ts), "date_unix_ts"

    return value, None
