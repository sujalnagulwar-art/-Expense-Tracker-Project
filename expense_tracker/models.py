"""Classes: inheritance, properties, magic methods, class/static methods."""
from datetime import date

from .exceptions import InvalidAmountError, InvalidCategoryError

CATEGORIES = ("food", "transport", "bills", "entertainment", "health", "other")


class Expense:
    """A single expense."""

    def __init__(self, amount, category, description="", when=None, expense_id=None):
        self.id = expense_id
        self.amount = amount          # goes through the property setter
        self.category = category      # goes through the property setter
        self.description = description
        self.date = when or date.today()

    # ---- properties (validation) ----
    @property
    def amount(self):
        return self._amount

    @amount.setter
    def amount(self, value):
        try:
            value = round(float(value), 2)
        except (TypeError, ValueError):
            raise InvalidAmountError(f"'{value}' is not a number") from None
        if value <= 0:
            raise InvalidAmountError("Amount must be greater than zero")
        self._amount = value

    @property
    def category(self):
        return self._category

    @category.setter
    def category(self, value):
        value = str(value).strip().lower()
        if not self.is_valid_category(value):
            raise InvalidCategoryError(f"Category must be one of {CATEGORIES}")
        self._category = value

    # ---- static / class methods ----
    @staticmethod
    def is_valid_category(name):
        return name in CATEGORIES

    @classmethod
    def from_dict(cls, data):
        """Rebuild the right class (Expense or RecurringExpense) from a dict."""
        common = dict(
            amount=data["amount"],
            category=data["category"],
            description=data.get("description", ""),
            when=date.fromisoformat(data["date"]),
            expense_id=data.get("id"),
        )
        if data.get("type") == "recurring":
            return RecurringExpense(frequency=data.get("frequency", "monthly"), **common)
        return Expense(**common)

    def to_dict(self):
        return {
            "type": "one-off",
            "id": self.id,
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "date": self.date.isoformat(),
        }

    # ---- magic methods ----
    def __str__(self):
        return f"#{self.id} {self.date} {self.category:<13} {self.amount:>9.2f}  {self.description}"

    def __repr__(self):
        return f"{type(self).__name__}({self.amount!r}, {self.category!r}, {self.description!r})"

    def __eq__(self, other):
        return isinstance(other, Expense) and self.to_dict() == other.to_dict()

    def __lt__(self, other):          # enables sorted() on expenses
        return (self.date, self.amount) < (other.date, other.amount)


class RecurringExpense(Expense):
    """An expense that repeats (inheritance + method overriding)."""

    PER_YEAR = {"weekly": 52, "monthly": 12, "yearly": 1}

    def __init__(self, amount, category, description="", when=None,
                 expense_id=None, frequency="monthly"):
        super().__init__(amount, category, description, when, expense_id)
        if frequency not in self.PER_YEAR:
            raise ValueError(f"frequency must be one of {list(self.PER_YEAR)}")
        self.frequency = frequency

    def yearly_cost(self):
        return round(self.amount * self.PER_YEAR[self.frequency], 2)

    def to_dict(self):
        data = super().to_dict()
        data.update(type="recurring", frequency=self.frequency)
        return data

    def __str__(self):
        return super().__str__() + f"  [{self.frequency}]"


class ExpenseBook:
    """A collection that behaves like a sequence (container magic methods)."""

    def __init__(self):
        self._items = []
        self._next_id = 1

    def add(self, expense):
        if expense.id is None:
            expense.id = self._next_id
        self._next_id = max(self._next_id, expense.id) + 1
        self._items.append(expense)
        return expense

    def remove(self, expense_id):
        before = len(self._items)
        self._items = [e for e in self._items if e.id != expense_id]
        return len(self._items) < before

    def __len__(self):
        return len(self._items)

    def __iter__(self):
        return iter(self._items)

    def __getitem__(self, index):
        return self._items[index]

    def __contains__(self, expense):
        return expense in self._items
