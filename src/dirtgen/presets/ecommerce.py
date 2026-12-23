"""E-commerce orders clean dataset preset (zero external dependencies)."""

from __future__ import annotations

import datetime as dt

from dirtgen.rng import DeterministicRNG

PRODUCTS = (
    ("SKU-0101", "Mechanical Keycap Set", 39.99),
    ("SKU-0142", "USB-C Logic Analyzer", 84.50),
    ("SKU-0210", "Soldering Iron Kit", 62.00),
    ("SKU-0318", "OLED Dev Module", 14.25),
    ("SKU-0405", "Desk Mat XL Dark", 24.99),
    ("SKU-0550", "Braided Serial Cable", 9.95),
    ("SKU-0602", "Aluminum Pi Case", 29.50),
    ("SKU-0799", "ESD Precision Tweezers", 12.00),
)

PAYMENT_METHODS = ("card", "upi", "bank_transfer", "wallet")
HEADERS = ["order_id", "order_date", "sku", "product", "qty", "unit_price", "payment", "country"]
COUNTRIES = ("IN", "US", "GB", "DE", "JP", "SG", "CA")


def generate(rows: int, rng: DeterministicRNG) -> tuple[list[str], list[list[str]]]:
    data: list[list[str]] = []
    base_date = dt.date(2025, 1, 1)

    for i in range(1, rows + 1):
        sku, product, price = rng.choice(PRODUCTS)
        order_date = (base_date + dt.timedelta(days=rng.randint(0, 700))).isoformat()
        qty = rng.randint(1, 6)
        data.append([
            f"{i:05d}",
            order_date,
            sku,
            product,
            str(qty),
            f"{price:.2f}",
            rng.choice(PAYMENT_METHODS),
            rng.choice(COUNTRIES),
        ])
    return list(HEADERS), data
