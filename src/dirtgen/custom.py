"""Load user-defined data schemas and column corruption profiles."""
import json
from datetime import date, timedelta
from pathlib import Path
from dirtgen.presets.customers import FIRST_NAMES, LAST_NAMES
from dirtgen.rng import DeterministicRNG


def load_columns(path: str) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except json.JSONDecodeError as exc:
        raise ValueError(f'Invalid JSON in {path}: line {exc.lineno}: {exc.msg}') from exc
    if not isinstance(data, dict) or set(data) != {'columns'} or not isinstance(data['columns'], dict) or not data['columns']:
        raise ValueError(f'{path}: expected a non-empty columns object')
    return data['columns']


def generate_schema(columns: dict, rows: int, seed: int | None):
    if rows < 0:
        raise ValueError('rows must be >= 0')
    types = {'id', 'name', 'email', 'date', 'integer', 'decimal', 'boolean'}
    for name, spec in columns.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError('schema column names must be non-empty strings')
        if isinstance(spec, list):
            if not spec or not all(isinstance(v, str) for v in spec):
                raise ValueError(f'{name}: sample values must be a non-empty list of strings')
            continue
        if not isinstance(spec, dict) or not isinstance(spec.get('type'), str) or spec['type'] not in types:
            raise ValueError(f'{name}: unknown or missing schema type')
        kind = spec['type']
        allowed = {'type', 'min', 'max'} if kind == 'integer' else {'type'}
        if set(spec) - allowed:
            raise ValueError(f'{name}: unsupported options for {kind}')
        if kind == 'integer':
            low, high = spec.get('min', 0), spec.get('max', 1000)
            if type(low) is not int or type(high) is not int or low > high:
                raise ValueError(f'{name}: integer min and max must be integers with min <= max')
    rng = DeterministicRNG(seed)
    data = []
    for row_index in range(rows):
        row = []
        for spec in columns.values():
            if isinstance(spec, list):
                value = rng.choice(spec)
            else:
                kind = spec['type']
                if kind == 'id':
                    value = str(row_index + 1)
                elif kind == 'name':
                    value = f'{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}'
                elif kind == 'email':
                    value = f'user{row_index + 1}-{rng.randint(1000, 9999)}@example.com'
                elif kind == 'date':
                    value = (date(2020, 1, 1) + timedelta(days=rng.randint(0, 2556))).isoformat()
                elif kind == 'integer':
                    value = str(rng.randint(spec.get('min', 0), spec.get('max', 1000)))
                elif kind == 'decimal':
                    cents = rng.randint(0, 100000)
                    value = f'{cents // 100}.{cents % 100:02d}'
                else:
                    value = rng.choice(['true', 'false'])
            row.append(value)
        data.append(row)
    return list(columns), data
