"""CLI tests: run ``python3 -m charge_planner`` as a subprocess."""

import json
import unittest

from charge_planner.tests import util

EXAMPLE_PRICES = util.repo_path("examples", "prices.csv")


def base_args(**overrides):
    """Build CLI arguments from the standard example, with overrides."""
    values = {
        "prices": EXAMPLE_PRICES,
        "need_kwh": "40",
        "max_kw": "11",
        "start": "2026-01-05T18:00",
        "deadline": "2026-01-06T06:00",
    }
    values.update(overrides)
    return util.base_args(
        values["prices"],
        need_kwh=values["need_kwh"],
        max_kw=values["max_kw"],
        start=values["start"],
        deadline=values["deadline"],
    )


def run(args):
    return util.run_cli(args)


class CliSuccessTest(unittest.TestCase):
    def test_worked_example_full_window(self):
        rc, out, err = run(base_args())
        self.assertEqual(rc, 0, err)
        self.assertEqual(err, "")
        data = json.loads(out)
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in data["schedule"]],
            [
                ("2026-01-06T00:00", 7.0),
                ("2026-01-06T01:00", 11.0),
                ("2026-01-06T02:00", 11.0),
                ("2026-01-06T03:00", 11.0),
            ],
        )
        self.assertEqual(data["total_kwh"], 40.0)
        self.assertEqual(data["total_cost"], 4.25)

    def test_worked_example_short_deadline(self):
        args = base_args(deadline="2026-01-06T02:00")
        rc, out, err = run(args)
        self.assertEqual(rc, 0, err)
        data = json.loads(out)
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in data["schedule"]],
            [
                ("2026-01-05T22:00", 7.0),
                ("2026-01-05T23:00", 11.0),
                ("2026-01-06T00:00", 11.0),
                ("2026-01-06T01:00", 11.0),
            ],
        )
        self.assertEqual(data["total_cost"], 5.33)

    def test_window_excludes_incomplete_slot(self):
        path = util.write_temp_csv(
            "start,price\n2026-01-05T18:00,0.10\n2026-01-05T19:00,0.20\n"
            "2026-01-05T20:00,0.30\n"
        )
        args = base_args(
            prices=path, need_kwh="2", max_kw="1",
            start="2026-01-05T18:00", deadline="2026-01-05T20:30",
        )
        rc, out, err = run(args)
        self.assertEqual(rc, 0, err)
        data = json.loads(out)
        # 20:00 would end at 21:00, after the 20:30 deadline, so it is unusable.
        self.assertEqual(
            [(entry["start"], entry["kwh"]) for entry in data["schedule"]],
            [("2026-01-05T18:00", 1.0), ("2026-01-05T19:00", 1.0)],
        )


class CliErrorTest(unittest.TestCase):
    def assert_input_error(self, args):
        rc, out, err = run(args)
        self.assertEqual(rc, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.strip())
        self.assertNotIn("Traceback", err)
        return err

    def test_missing_prices_file(self):
        err = self.assert_input_error(
            base_args(prices="/tmp/charge_planner-no-such-file.csv")
        )
        self.assertIn("charge_planner", err)

    def test_bad_header(self):
        path = util.write_temp_csv("foo,bar\n2026-01-05T18:00,0.10\n")
        self.assert_input_error(base_args(prices=path))

    def test_bad_row(self):
        path = util.write_temp_csv("start,price\n2026-01-05T18:00\n")
        self.assert_input_error(base_args(prices=path))

    def test_bad_price_value(self):
        path = util.write_temp_csv("start,price\n2026-01-05T18:00,abc\n")
        self.assert_input_error(base_args(prices=path))

    def test_duplicate_start(self):
        path = util.write_temp_csv(
            "start,price\n2026-01-05T18:00,0.10\n2026-01-05T18:00,0.20\n"
        )
        self.assert_input_error(base_args(prices=path))

    def test_need_kwh_zero(self):
        self.assert_input_error(base_args(need_kwh="0"))

    def test_max_kw_zero(self):
        self.assert_input_error(base_args(max_kw="0"))

    def test_deadline_before_start(self):
        self.assert_input_error(
            base_args(deadline="2026-01-05T18:00", start="2026-01-05T18:00")
        )

    def test_unknown_argument(self):
        args = base_args() + ["--bogus", "x"]
        self.assert_input_error(args)

    def test_missing_required_argument(self):
        self.assert_input_error(["--prices", EXAMPLE_PRICES])

    def test_need_kwh_negative(self):
        self.assert_input_error(base_args(need_kwh="-5"))

    def test_max_kw_negative(self):
        self.assert_input_error(base_args(max_kw="-1"))

    def test_bad_need_value(self):
        self.assert_input_error(base_args(need_kwh="abc"))

    def test_bad_start_value(self):
        self.assert_input_error(base_args(start="not-a-date"))

    def test_deadline_before_start(self):
        self.assert_input_error(
            base_args(start="2026-01-05T18:00", deadline="2026-01-05T17:00")
        )


class CliInsufficientEnergyTest(unittest.TestCase):
    def test_not_enough_usable_slots(self):
        args = base_args(need_kwh="200")
        rc, out, err = run(args)
        self.assertEqual(rc, 2)
        self.assertEqual(out, "")
        self.assertTrue(err.strip())
        self.assertNotIn("Traceback", err)
        self.assertIn("missing", err)
