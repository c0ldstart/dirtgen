"""Customers clean dataset preset (zero external dependencies)."""

from __future__ import annotations

import datetime as dt

from dirtgen.rng import DeterministicRNG

FIRST_NAMES = (
    "Priya", "Aarav", "Rohan", "Ananya", "Kabir", "Meera", "Vikram", "Diya",
    "Arjun", "Kavya", "Siddharth", "Neha", "Elena", "Marcus", "Hannah", "Kenji",
    "Sofia", "Lucas", "Amira", "Noah",
)

LAST_NAMES = (
    "Nair", "Sharma", "Patel", "Iyer", "Deshmukh", "Kulkarni", "Mehta", "Verma",
    "Rao", "Joshi", "Müller", "García", "Tanaka", "O'Brien", "Kim", "Bennett",
    "Silva", "Hassan", "Novak", "Roy",
)

CITIES = (
    "Mumbai", "Bengaluru", "Pune", "Hyderabad", "Amravati", "Delhi", "Chennai",
    "London", "Berlin", "Tokyo", "Toronto", "Singapore", "Austin", "Dublin",
)

DOMAINS = ("example.com", "mail.test", "acme.org", "corp.local", "inbox.dev")
PLANS = ("free", "starter", "pro", "enterprise")

HEADERS = ["id", "name", "email", "city", "plan", "joined", "lifetime_spend"]


def generate(rows: int, rng: DeterministicRNG) -> tuple[list[str], list[list[str]]]:
    data: list[list[str]] = []
    start_date = dt.date(2021, 1, 1)

    for i in range(1, rows + 1):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        slug_last = last.lower().replace("'", "").replace("ü", "u").replace("í", "i")
        email = f"{first.lower()}.{slug_last}{rng.randint(1, 99)}@{rng.choice(DOMAINS)}"
        joined = (start_date + dt.timedelta(days=rng.randint(0, 2100))).isoformat()
        spend = f"{rng.uniform(0, 4800):.2f}"
        data.append([
            f"{i:05d}",
            f"{first} {last}",
            email,
            rng.choice(CITIES),
            rng.choice(PLANS),
            joined,
            spend,
        ])
    return list(HEADERS), data
