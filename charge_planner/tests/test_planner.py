"""Unit tests for the pure planning logic in ``charge_planner.planner``."""

import unittest

from charge_planner.planner import InsufficientEnergyError, InputError, plan
from charge_planner.tests.util import example_prices, example_rows

START = "2026-01-05T18:00"
FULL_DEADLINE = "2026-01-06T06:00"
SHORT_DEADLINE = "2026-01-06T02:00"


def dt(text):
    from charge_planner.planner import parse_datetime

    return parse_datetime(text)


class WorkedExampleTest(unittest.TestCase):
    def test_first_worked_example(self):
        result = plan(example_prices(), 40, 11, dt(START), dt(FULL_DEADLINE))
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in result["schedule"]],
            [
                ("2026-01-06T00:00", 7.0),
                ("2026-01-06T01:00", 11.0),
                ("2026-01-06T02:00", 11.0),
                ("2026-01-06T03:00", 11.0),
            ],
        )
        self.assertEqual(result["total_kwh"], 40.0)
        self.assertEqual(result["total_cost"], 4.25)

    def test_second_worked_example(self):
        result = plan(example_prices(), 40, 11, dt(START), dt(SHORT_DEADLINE))
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in result["schedule"]],
            [
                ("2026-01-05T22:00", 7.0),
                ("2026-01-05T23:00", 11.0),
                ("2026-01-06T00:00", 11.0),
                ("2026-01-06T01:00", 11.0),
            ],
        )
        self.assertEqual(result["total_kwh"], 40.0)
        self.assertEqual(result["total_cost"], 5.33)


class SelectionTest(unittest.TestCase):
    def test_equal_prices_use_earlier_slot_first(self):
        from charge_planner.tests.util import parse_rows

        rows = parse_rows(
            [
                ("2026-01-05T10:00", 0.5),
                ("2026-01-05T11:00", 0.5),
                ("2026-01-05T12:00", 0.5),
            ]
        )
        # Only two of the three equal-price slots fit, so the earlier
        # ones (10:00 and 11:00) must be chosen.
        result = plan(rows, 2, 1, dt("2026-01-05T10:00"), dt("2026-01-05T13:00"))
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in result["schedule"]],
            [("2026-01-05T10:00", 1.0), ("2026-01-05T11:00", 1.0)],
        )

    def test_partial_last_slot(self):
        from charge_planner.tests.util import parse_rows

        rows = parse_rows(
            [
                ("2026-01-05T00:00", 0.10),
                ("2026-01-05T01:00", 0.20),
                ("2026-01-05T02:00", 0.30),
            ]
        )
        result = plan(rows, 5, 2, dt("2026-01-05T00:00"), dt("2026-01-05T04:00"))
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in result["schedule"]],
            [
                ("2026-01-05T00:00", 2.0),
                ("2026-01-05T01:00", 2.0),
                ("2026-01-05T02:00", 1.0),
            ],
        )
        self.assertEqual(result["total_kwh"], 5.0)
        self.assertEqual(result["total_cost"], 0.9)

    def test_window_excludes_incomplete_slots(self):
        from charge_planner.tests.util import parse_rows

        rows = parse_rows(
            [
                ("2026-01-05T18:00", 0.10),
                ("2026-01-05T19:00", 0.20),
                ("2026-01-05T20:00", 0.30),
            ]
        )
        result = plan(rows, 2, 1, dt("2026-01-05T18:00"), dt("2026-01-05T20:30"))
        # 20:00 is not usable because it would end at 21:00, after the deadline.
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in result["schedule"]],
            [("2026-01-05T18:00", 1.0), ("2026-01-05T19:00", 1.0)],
        )

    def test_window_requires_start_at_or_after_start(self):
        from charge_planner.tests.util import parse_rows

        rows = parse_rows(
            [
                ("2026-01-05T17:00", 0.10),
                ("2026-01-05T18:00", 0.20),
            ]
        )
        result = plan(rows, 1, 1, dt("2026-01-05T18:00"), dt("2026-01-05T20:00"))
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in result["schedule"]],
            [("2026-01-05T18:00", 1.0)],
        )


class ErrorTest(unittest.TestCase):
    def test_insufficient_energy(self):
        with self.assertRaises(InsufficientEnergyError):
            plan(example_prices(), 200, 11, dt(START), dt(FULL_DEADLINE))

    def test_zero_need(self):
        with self.assertRaises(InputError):
            plan(example_prices(), 0, 11, dt(START), dt(FULL_DEADLINE))

    def test_negative_need(self):
        with self.assertRaises(InputError):
            plan(example_prices(), -5, 11, dt(START), dt(FULL_DEADLINE))

    def test_zero_max_kw(self):
        with self.assertRaises(InputError):
            plan(example_prices(), 5, 0, dt(START), dt(FULL_DEADLINE))

    def test_deadline_before_start(self):
        with self.assertRaises(InputError):
            plan(example_prices(), 5, 11, dt("2026-01-06T06:00"), dt("2026-01-05T18:00"))

    def test_bad_date_string(self):
        with self.assertRaises(InputError):
            plan(example_prices(), 5, 11, "not-a-date", dt(FULL_DEADLINE))

    def test_bad_price_row(self):
        with self.assertRaises(InputError):
            plan([("2026-01-05T18:00", "free")], 5, 11, dt(START), dt(FULL_DEADLINE))


if __name__ == "__main__":
    unittest.main()
