"""Pure planning logic for the charge planner.

This module holds the CSV parsing and the planning algorithm only; the
command-line interface lives in ``charge_planner/__main__.py``.
"""

from __future__ import annotations

import csv
import math
from datetime import datetime, timedelta

_EPS = 1e-9


class InputError(ValueError):
    """Invalid input: unreadable file, bad header or row, bad arguments."""


class InsufficientEnergyError(Exception):
    """The usable slots cannot supply the requested energy."""


def parse_datetime(text):
    """Parse an ISO local date-time such as ``2026-01-05T18:00``."""
    if not isinstance(text, str):
        raise InputError("invalid date-time: expected a string, got %r" % (text,))
    stripped = text.strip()
    if "T" not in stripped:
        raise InputError("invalid date-time %r: expected YYYY-MM-DDTHH:MM" % (text,))
    try:
        moment = datetime.fromisoformat(stripped)
    except ValueError:
        raise InputError("invalid date-time %r" % (text,)) from None
    if moment.tzinfo is not None:
        raise InputError("invalid date-time %r: timezone not supported" % (text,))
    return moment


def parse_float(value, what):
    """Parse a finite float; ``value`` may be a number or a string."""
    if value is None or isinstance(value, bool):
        raise InputError("invalid %s: %r" % (what, value))
    if isinstance(value, (int, float)):
        number = float(value)
    else:
        try:
            number = float(str(value).strip())
        except (TypeError, ValueError):
            raise InputError("invalid %s: %r" % (what, value)) from None
    if not math.isfinite(number):
        raise InputError("invalid %s: %r" % (what, value))
    return number


def format_datetime(moment):
    """Format a datetime as ``YYYY-MM-DDTHH:MM``."""
    return moment.strftime("%Y-%m-%dT%H:%M")


def _as_datetime(value, what):
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            raise InputError("invalid %s: timezone not supported" % (what,))
        return value
    return parse_datetime(value)


def load_prices(path):
    """Read a prices CSV and return a list of ``(start, price)`` tuples.

    The file must have a ``start,price`` header; extra columns are
    ignored.  A bad header, a bad row or a duplicate ``start`` is an
    :class:`InputError`.
    """
    try:
        with open(path, "r", newline="") as handle:
            rows = list(csv.reader(handle))
    except OSError as exc:
        raise InputError(
            "cannot read prices file %r: %s" % (path, exc.strerror or exc)
        ) from None
    except csv.Error as exc:
        raise InputError("cannot parse prices file %r: %s" % (path, exc)) from None

    if not rows:
        raise InputError("bad header in %r: file is empty" % (path,))
    header = [cell.strip() for cell in rows[0]]
    if len(header) < 2 or header[0] != "start" or header[1] != "price":
        raise InputError("bad header in %r: expected 'start,price'" % (path,))

    prices = []
    seen = set()
    for lineno, row in enumerate(rows[1:], start=2):
        if not row or all(cell.strip() == "" for cell in row):
            continue
        if len(row) < 2:
            raise InputError(
                "bad row in %r at line %d: expected 'start,price'" % (path, lineno)
            )
        start = _as_datetime(row[0], "start")
        price = parse_float(row[1], "price at line %d" % lineno)
        if start in seen:
            raise InputError(
                "duplicate start %s in %r at line %d"
                % (format_datetime(start), path, lineno)
            )
        seen.add(start)
        prices.append((start, price))
    return prices


def plan(prices, need_kwh, max_kw, start, deadline):
    """Compute the cheapest charging schedule.

    ``prices`` is a list of ``(start, price)`` pairs (as produced by
    :func:`load_prices`).  ``start`` and ``deadline`` are the plug-in
    and deadline datetimes (they may also be given as strings).

    A slot is usable only if it starts at or after ``start`` and ends
    (start + 1 hour) at or before ``deadline``.  Usable slots are used
    cheapest first; on equal prices the earlier slot comes first.  Each
    chosen slot gets ``min(max_kw, still needed)`` kWh, so only the
    last chosen slot can be partial.

    Returns a dict with the JSON-serializable result:

    ``{"schedule": [...], "total_kwh": ..., "total_cost": ...}``

    Raises :class:`InputError` for invalid arguments and
    :class:`InsufficientEnergyError` when the usable slots cannot add
    ``need_kwh`` kWh.
    """
    need = parse_float(need_kwh, "--need-kwh value")
    power = parse_float(max_kw, "--max-kw value")
    if need <= 0:
        raise InputError("--need-kwh must be > 0")
    if power <= 0:
        raise InputError("--max-kw must be > 0")
    start_at = _as_datetime(start, "--start value")
    deadline_at = _as_datetime(deadline, "--deadline value")
    if deadline_at <= start_at:
        raise InputError("--deadline must be after --start")

    slots = []
    for item in prices:
        if isinstance(item, dict) or not isinstance(item, (tuple, list)) or len(item) != 2:
            raise InputError("bad price entry: expected (start, price), got %r" % (item,))
        slot_start = _as_datetime(item[0], "start")
        slot_price = parse_float(item[1], "price")
        slots.append((slot_start, slot_price))

    usable = [
        (slot_start, slot_price)
        for slot_start, slot_price in slots
        if slot_start >= start_at and slot_start + timedelta(hours=1) <= deadline_at
    ]
    ordered = sorted(usable, key=lambda item: (item[1], item[0]))

    remaining = need
    chosen = []
    for slot_start, slot_price in ordered:
        if remaining <= 0:
            break
        kwh = power if power < remaining else remaining
        chosen.append((slot_start, kwh, slot_price))
        remaining -= kwh
    if remaining > _EPS:
        available = need - remaining
        raise InsufficientEnergyError(
            "not enough usable slots: need %s kWh, only %s kWh available, missing %s kWh"
            % (need, available, remaining)
        )

    chosen.sort(key=lambda item: item[0])
    schedule = []
    total_kwh = 0.0
    total_cost = 0.0
    for slot_start, kwh, slot_price in chosen:
        cost = kwh * slot_price
        total_kwh += kwh
        total_cost += cost
        schedule.append(
            {
                "start": format_datetime(slot_start),
                "kwh": round(kwh, 3),
                "price": slot_price,
                "cost": round(cost, 4),
            }
        )
    return {
        "schedule": schedule,
        "total_kwh": round(total_kwh, 3),
        "total_cost": round(total_cost, 2),
    }
