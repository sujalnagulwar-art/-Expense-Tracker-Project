"""File handling with JSON, context managers and try/except/else."""
import json
import math

from .exceptions import InvalidAmountError, StorageError
from .models import Expense, ExpenseBook

DEFAULT_PATH = "expenses.json"
DEFAULT_BUDGET_PATH = "budget.json"
DEFAULT_MONTHLY_LIMIT = 1000.0


def save(book, path=DEFAULT_PATH):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump([e.to_dict() for e in book], f, indent=2)
    except OSError as err:
        raise StorageError(f"Could not save to {path}: {err}") from err


def load(path=DEFAULT_PATH):
    book = ExpenseBook()
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return book                        # first run: start empty
    except json.JSONDecodeError as err:
        raise StorageError(f"{path} is corrupted: {err}") from err
    else:
        for item in data:
            book.add(Expense.from_dict(item))
    return book


def save_budget(limit, path=DEFAULT_BUDGET_PATH):
    try:
        limit = float(limit)
    except (TypeError, ValueError):
        raise InvalidAmountError("Monthly limit must be a positive number") from None
    if not math.isfinite(limit) or limit <= 0:
        raise InvalidAmountError("Monthly limit must be a positive number")
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"monthly_limit": limit}, f, indent=2)
    except OSError as err:
        raise StorageError(f"Could not save budget to {path}: {err}") from err
    return limit


def load_budget(path=DEFAULT_BUDGET_PATH):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return DEFAULT_MONTHLY_LIMIT
    except (OSError, json.JSONDecodeError) as err:
        raise StorageError(f"Could not load budget from {path}: {err}") from err
    try:
        limit = float(data["monthly_limit"])
    except (KeyError, TypeError, ValueError):
        raise StorageError(f"{path} does not contain a valid monthly limit") from None
    if not math.isfinite(limit) or limit <= 0:
        raise StorageError(f"{path} does not contain a valid monthly limit")
    return limit


def export_csv(book, path="expenses.csv"):
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("id,date,category,amount,description\n")
            for e in book:
                f.write(f'{e.id},{e.date},{e.category},{e.amount},"{e.description}"\n')
    except OSError as err:
        raise StorageError(f"Could not export CSV: {err}") from err
