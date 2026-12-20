"""Generators, lambdas, closures, map/filter and string formatting."""
from functools import reduce


def totals_by_category(expenses):
    totals = {}
    for e in expenses:
        totals[e.category] = round(totals.get(e.category, 0) + e.amount, 2)
    return totals


def top_n(expenses, n=3):
    return sorted(expenses, key=lambda e: e.amount, reverse=True)[:n]


def grand_total(expenses):
    return round(reduce(lambda acc, e: acc + e.amount, expenses, 0), 2)


def search(expenses, keyword):
    keyword = keyword.lower()
    return list(filter(lambda e: keyword in e.description.lower(), expenses))


def running_total(expenses):
    """Generator: yields (date, cumulative_total) lazily."""
    total = 0
    for e in sorted(expenses):
        total += e.amount
        yield e.date, round(total, 2)


def monthly_totals(expenses):
    """Generator: yields ('YYYY-MM', total) in chronological order."""
    buckets = {}
    for e in expenses:
        key = e.date.strftime("%Y-%m")
        buckets[key] = buckets.get(key, 0) + e.amount
    for key in sorted(buckets):
        yield key, round(buckets[key], 2)


def make_budget_checker(limit):
    """Closure: remembers how much has been spent between calls."""
    spent = 0

    def check(amount):
        nonlocal spent
        spent += amount
        return round(limit - spent, 2)   # remaining budget

    return check


def bar(value, max_value, width=30):
    filled = int(width * value / max_value) if max_value else 0
    return "█" * filled
