import os
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from io import StringIO
from unittest.mock import patch

from expense_tracker import analytics, cli, storage
from expense_tracker.exceptions import InvalidAmountError, InvalidCategoryError
from expense_tracker.models import Expense, ExpenseBook, RecurringExpense


class TestModels(unittest.TestCase):
    def test_invalid_amount(self):
        with self.assertRaises(InvalidAmountError):
            Expense("abc", "food")
        with self.assertRaises(InvalidAmountError):
            Expense(-5, "food")

    def test_invalid_category(self):
        with self.assertRaises(InvalidCategoryError):
            Expense(10, "spaceships")

    def test_recurring_yearly_cost(self):
        self.assertEqual(RecurringExpense(10, "bills", frequency="monthly").yearly_cost(), 120)

    def test_sorting(self):
        a = Expense(5, "food", when=date(2026, 1, 2))
        b = Expense(5, "food", when=date(2026, 1, 1))
        self.assertEqual(sorted([a, b]), [b, a])


class TestAnalytics(unittest.TestCase):
    def setUp(self):
        self.items = [Expense(10, "food", "lunch", date(2026, 1, 5)),
                      Expense(30, "bills", "power", date(2026, 2, 1)),
                      Expense(5, "food", "snack", date(2026, 2, 3))]

    def test_totals(self):
        self.assertEqual(analytics.totals_by_category(self.items), {"food": 15, "bills": 30})

    def test_generators(self):
        self.assertEqual(list(analytics.monthly_totals(self.items)),
                         [("2026-01", 10), ("2026-02", 35)])
        self.assertEqual(list(analytics.running_total(self.items))[-1][1], 45)

    def test_closure(self):
        check = analytics.make_budget_checker(100)
        check(30)
        self.assertEqual(check(20), 50)


class TestStorage(unittest.TestCase):
    def test_roundtrip(self):
        book = ExpenseBook()
        book.add(Expense(12.5, "food", "pizza"))
        book.add(RecurringExpense(40, "bills", "gym", frequency="monthly"))
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "data.json")
            storage.save(book, path)
            loaded = storage.load(path)
        self.assertEqual(len(loaded), 2)
        self.assertIsInstance(loaded[1], RecurringExpense)

    def test_budget_roundtrip_and_default(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "budget.json")
            self.assertEqual(storage.load_budget(path), storage.DEFAULT_MONTHLY_LIMIT)
            storage.save_budget(2500, path)
            self.assertEqual(storage.load_budget(path), 2500)

    def test_budget_rejects_non_positive_limit(self):
        with self.assertRaises(InvalidAmountError):
            storage.save_budget(0)


class TestCLI(unittest.TestCase):
    def test_report_budget_counts_only_current_month(self):
        today = date.today()
        previous_month = today - timedelta(days=35)
        book = ExpenseBook()
        book.add(Expense(20, "food", "this month", today))
        book.add(Expense(30, "bills", "previous month", previous_month))

        output = StringIO()
        with redirect_stdout(output):
            cli.show_report(book, 100)

        self.assertIn("Budget left this month (limit 100.00): 80.00", output.getvalue())

    @patch("expense_tracker.cli.storage.save_budget", return_value=2400)
    @patch("builtins.input", return_value="2400")
    def test_set_monthly_limit_saves_and_updates_setting(self, _input, save_budget):
        settings = {"monthly_limit": 1000}
        with redirect_stdout(StringIO()):
            cli.set_monthly_limit(settings)

        save_budget.assert_called_once_with(2400)
        self.assertEqual(settings["monthly_limit"], 2400)


if __name__ == "__main__":
    unittest.main()
