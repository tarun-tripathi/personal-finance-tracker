import os
import tempfile
import unittest
from datetime import date
from decimal import Decimal

from finance_tracker import Tracker, to_date, to_money


class TypeCastingTests(unittest.TestCase):
    def test_strings_and_numbers_become_decimal(self):
        self.assertEqual(to_money("1,250.5"), Decimal("1250.50"))
        self.assertEqual(to_money(100), Decimal("100.00"))

    def test_decimal_arithmetic_is_exact(self):
        self.assertEqual(to_money("0.1") + to_money("0.2"), Decimal("0.30"))

    def test_rejects_bad_values(self):
        for bad in ("abc", "-5", "0", "nan"):
            with self.assertRaises(ValueError):
                to_money(bad)
        with self.assertRaises(TypeError):
            to_money(True)

    def test_date_parsing(self):
        self.assertEqual(to_date("2026-03-01"), date(2026, 3, 1))
        with self.assertRaises(ValueError):
            to_date("01/03/2026")


class TrackerTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".csv")
        os.close(fd)
        os.remove(self.path)
        self.tracker = Tracker(self.path)
        self.tracker.add("income", "50000", "salary")
        self.tracker.add("expense", "1200.75", "food")
        self.tracker.add("expense", "800", "food")

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_totals_and_balance(self):
        self.assertEqual(self.tracker.total("expense"), Decimal("2000.75"))
        self.assertEqual(self.tracker.balance(), Decimal("47999.25"))

    def test_category_breakdown(self):
        self.assertEqual(self.tracker.by_category(), {"Food": Decimal("2000.75")})

    def test_persistence_round_trip(self):
        reloaded = Tracker(self.path)
        self.assertEqual(reloaded.balance(), self.tracker.balance())

    def test_shallow_copy_shares_inner_dicts(self):
        view = self.tracker.view()
        view.append({"fake": True})
        self.assertEqual(len(self.tracker.transactions), 3)  # new list
        view[0]["category"] = "Changed"
        self.assertEqual(self.tracker.transactions[0]["category"], "Changed")  # same dict

    def test_simulation_does_not_change_real_data(self):
        before = self.tracker.balance()
        projected = self.tracker.simulate_expense("1000", "travel")
        self.assertEqual(projected, before - Decimal("1000.00"))
        self.assertEqual(self.tracker.balance(), before)
        self.assertEqual(len(self.tracker.transactions), 3)


if __name__ == "__main__":
    unittest.main()
