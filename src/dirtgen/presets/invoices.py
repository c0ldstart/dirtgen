"""Invoices clean dataset preset (zero external dependencies)."""

from __future__ import annotations

import datetime as dt

from dirtgen.rng import DeterministicRNG

VENDORS = (
    "Northwind Supply", "BlueChip Components", "Kaveri Logistics",
    "Redwood Circuits", "Solstice Cloud", "Apex Fabrication",
    "SignalWorks Lab", "Deccan Freight", "Helios Power", "ByteForge Ltd",
)

STATUSES = ("paid", "pending", "overdue", "refunded")
HEADERS = ["invoice_id", "vendor", "issue_date", "due_date", "subtotal", "tax", "total", "status"]


def generate(rows: int, rng: DeterministicRNG) -> tuple[list[str], list[list[str]]]:
    data: list[list[str]] = []
    base_date = dt.date(2024, 1, 1)

    for i in range(1, rows + 1):
        issued = base_date + dt.timedelta(days=rng.randint(0, 1000))
        due = issued + dt.timedelta(days=rng.choice([15, 30, 45, 60]))
        subtotal = round(rng.uniform(45.0, 9500.0), 2)
        tax = round(subtotal * 0.18, 2)
        total = round(subtotal + tax, 2)
        data.append([
            f"{i:06d}",
            rng.choice(VENDORS),
            issued.isoformat(),
            due.isoformat(),
            f"{subtotal:.2f}",
            f"{tax:.2f}",
            f"{total:.2f}",
            rng.choice(STATUSES),
        ])
    return list(HEADERS), data
