"""Custom exception hierarchy (PE2: exceptions & inheritance)."""


class ExpenseTrackerError(Exception):
    """Base class for all project errors."""


class InvalidAmountError(ExpenseTrackerError):
    """Raised when an amount is not a positive number."""


class InvalidCategoryError(ExpenseTrackerError):
    """Raised when a category is not in the allowed list."""


class StorageError(ExpenseTrackerError):
    """Raised when reading or writing the data file fails."""
