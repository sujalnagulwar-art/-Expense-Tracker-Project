"""Command-line interface."""
import platform
import random
import sys
from datetime import date, timedelta

from . import __version__, analytics, storage
from .decorators import log_action
from .exceptions import ExpenseTrackerError
from .models import CATEGORIES, Expense, ExpenseBook, RecurringExpense

MENU = """
╔══════════════════════════════╗
║   💰 EXPENSE TRACKER  v{ver} ║
╠══════════════════════════════╣
║ 1. Add expense               ║
║ 2. List expenses             ║
║ 3. Search                    ║
║ 4. Report                    ║
║ 5. Delete expense            ║
║ 6. Export to CSV             ║
║ 7. Set monthly limit         ║
║ 0. Save & quit               ║
╚══════════════════════════════╝"""


@log_action
def add_expense(book):
    amount = input("Amount: ")
    category = input(f"Category {CATEGORIES}: ")
    description = input("Description: ")
    if input("Recurring monthly? (y/n): ").strip().lower() == "y":
        expense = RecurringExpense(amount, category, description)
    else:
        expense = Expense(amount, category, description)
    book.add(expense)
    print("✅ Added:", expense)


def list_expenses(book):
    if not len(book):
        print("No expenses yet.")
    for e in sorted(book):
        print(e)


def search_expenses(book):
    for e in analytics.search(book, input("Keyword: ")):
        print(e)


def show_report(book, monthly_limit):
    if not len(book):
        print("Nothing to report yet.")
        return
    totals = analytics.totals_by_category(book)
    biggest = max(totals.values())
    print("\n--- Spending by category ---")
    for cat, value in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
        print(f"{cat:<14}{value:>10.2f}  {analytics.bar(value, biggest)}")
    print(f"{'TOTAL':<14}{analytics.grand_total(book):>10.2f}")

    print("\n--- Top 3 expenses ---")
    for e in analytics.top_n(book):
        print(e)

    print("\n--- Monthly totals ---")
    for month, total in analytics.monthly_totals(book):
        print(f"{month}  {total:>10.2f}")

    recurring = [e for e in book if isinstance(e, RecurringExpense)]
    if recurring:
        print("\n--- Recurring: yearly cost ---")
        for e in recurring:
            print(f"{e.description:<20}{e.yearly_cost():>10.2f}")

    this_month = date.today().strftime("%Y-%m")
    spent = sum(e.amount for e in book if e.date.strftime("%Y-%m") == this_month)
    remaining = analytics.make_budget_checker(monthly_limit)(spent)
    print(f"\nBudget left this month (limit {monthly_limit:.2f}): {remaining:.2f}")


def set_monthly_limit(settings):
    try:
        limit = float(input("New monthly limit: "))
    except ValueError:
        print("❌ Please enter a valid number.")
        return
    try:
        settings["monthly_limit"] = storage.save_budget(limit)
    except ExpenseTrackerError as err:
        print("❌", err)
        return
    print(f"✅ Monthly limit set to {limit:.2f}")


def delete_expense(book):
    try:
        expense_id = int(input("ID to delete: "))
    except ValueError:
        print("❌ Please enter a number.")
        return
    print("🗑️  Deleted." if book.remove(expense_id) else "ID not found.")


def seed_demo(book):
    samples = [("Groceries", "food", 20, 90), ("Bus pass", "transport", 15, 60),
               ("Cinema", "entertainment", 10, 40), ("Pharmacy", "health", 8, 50)]
    for _ in range(12):
        desc, cat, low, high = random.choice(samples)
        when = date.today() - timedelta(days=random.randint(0, 75))
        book.add(Expense(random.randint(low, high), cat, desc, when))
    book.add(RecurringExpense(55, "bills", "Internet", frequency="monthly"))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    print(f"Python {platform.python_version()} on {platform.system()}")
    try:
        book = storage.load()
    except ExpenseTrackerError as err:
        print("⚠️ ", err)
        book = ExpenseBook()
    try:
        settings = {"monthly_limit": storage.load_budget()}
    except ExpenseTrackerError as err:
        print("⚠️ ", err)
        return
    if "--demo" in argv:
        seed_demo(book)

    actions = {"1": add_expense, "2": list_expenses, "3": search_expenses,
               "4": lambda b: show_report(b, settings["monthly_limit"]),
               "5": delete_expense, "6": lambda b: storage.export_csv(b),
               "7": lambda _: set_monthly_limit(settings)}
    while True:
        print(MENU.format(ver=__version__))
        choice = input("Choose: ").strip()
        if choice == "0":
            storage.save(book)
            print("Saved. Goodbye 👋")
            break
        action = actions.get(choice)
        if action is None:
            print("Unknown option.")
            continue
        try:
            action(book)
        except ExpenseTrackerError as err:
            print("❌", err)
