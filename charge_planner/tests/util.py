"""Shared helpers for the charge_planner tests."""

import os
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EXAMPLE_CSV = """start,price
2026-01-05T18:00,0.32
2026-01-05T19:00,0.35
2026-01-05T20:00,0.28
2026-01-05T21:00,0.22
2026-01-05T22:00,0.18
2026-01-05T23:00,0.15
2026-01-06T00:00,0.12
2026-01-06T01:00,0.10
2026-01-06T02:00,0.10
2026-01-06T03:00,0.11
2026-01-06T04:00,0.14
2026-01-06T05:00,0.19
"""

EXAMPLE_ROWS = [
    ("2026-01-05T18:00", 0.32),
    ("2026-01-05T19:00", 0.35),
    ("2026-01-05T20:00", 0.28),
    ("2026-01-05T21:00", 0.22),
    ("2026-01-05T22:00", 0.18),
    ("2026-01-05T23:00", 0.15),
    ("2026-01-06T00:00", 0.12),
    ("2026-01-06T01:00", 0.10),
    ("2026-01-06T02:00", 0.10),
    ("2026-01-06T03:00", 0.11),
    ("2026-01-06T04:00", 0.14),
    ("2026-01-06T05:00", 0.19),
]


def repo_path(*parts):
    return os.path.join(REPO_ROOT, *parts)


def parse_rows(rows):
    """Turn ``[(start, price), ...]`` into ``(datetime, float)`` pairs."""
    from charge_planner.planner import parse_datetime

    parsed = []
    for start, price in rows:
        parsed.append((parse_datetime(start), float(price)))
    return parsed


def example_prices():
    """The standard example prices as ``(datetime, float)`` pairs."""
    from charge_planner.planner import load_prices

    path = repo_path("examples", "prices.csv")
    return load_prices(path)


def example_rows():
    """The standard example rows as ``(datetime, float)`` pairs."""
    return parse_rows(EXAMPLE_ROWS)


def write_temp_csv(text):
    """Write ``text`` to a temporary CSV file and return its path."""
    handle, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(handle, "w") as stream:
        stream.write(text)
    return path


def run_cli(args, cwd=None):
    """Run ``python3 -m charge_planner`` and return (rc, stdout, stderr)."""
    command = [sys.executable, "-m", "charge_planner"] + list(args)
    completed = subprocess.run(
        command,
        cwd=cwd or REPO_ROOT,
        capture_output=True,
        text=True,
    )
    return completed.returncode, completed.stdout, completed.stderr


def base_args(prices, need_kwh="40", max_kw="11", start="2026-01-05T18:00", deadline="2026-01-06T06:00"):
    """The standard CLI arguments, with ``prices`` first."""
    return [
        "--prices", prices,
        "--need-kwh", need_kwh,
        "--max-kw", max_kw,
        "--start", start,
        "--deadline", deadline,
    ]
