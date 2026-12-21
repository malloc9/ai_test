"""Command-line entry point: ``python3 -m charge_planner``."""

from __future__ import annotations

import argparse
import json
import sys

from .planner import (
    InputError,
    InsufficientEnergyError,
    load_prices,
    parse_datetime,
    parse_float,
    plan,
)


class _UsageError(Exception):
    """Raised instead of argparse's exit-2 behaviour for bad arguments."""


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise _UsageError(message)


def build_parser():
    parser = _ArgumentParser(
        prog="python3 -m charge_planner",
        description="Turn hourly electricity prices into the cheapest EV charging schedule.",
    )
    parser.add_argument("--prices", dest="prices", required=True, metavar="FILE",
                        help="CSV with header 'start,price'")
    parser.add_argument("--need-kwh", dest="need_kwh", required=True, metavar="N",
                        help="energy to add, in kWh (> 0)")
    parser.add_argument("--max-kw", dest="max_kw", required=True, metavar="P",
                        help="charger power in kW (> 0)")
    parser.add_argument("--start", dest="start", required=True, metavar="DATETIME",
                        help="plug-in time (ISO local date-time)")
    parser.add_argument("--deadline", dest="deadline", required=True, metavar="DATETIME",
                        help="charging deadline (ISO local date-time)")
    return parser


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    try:
        args = build_parser().parse_args(list(argv))
    except _UsageError as exc:
        print("charge_planner: error: %s" % (exc,), file=sys.stderr)
        return 1

    try:
        need_kwh = parse_float(args.need_kwh, "--need-kwh value")
        max_kw = parse_float(args.max_kw, "--max-kw value")
        start = parse_datetime(args.start)
        deadline = parse_datetime(args.deadline)
        prices = load_prices(args.prices)
        result = plan(prices, need_kwh, max_kw, start, deadline)
    except InputError as exc:
        print("charge_planner: error: %s" % (exc,), file=sys.stderr)
        return 1
    except InsufficientEnergyError as exc:
        print("charge_planner: error: %s" % (exc,), file=sys.stderr)
        return 2

    json.dump(result, sys.stdout)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
