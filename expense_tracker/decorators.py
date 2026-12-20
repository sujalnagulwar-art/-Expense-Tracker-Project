"""Decorators (PE2: closures, *args/**kwargs, functools.wraps)."""
import functools
from datetime import datetime

LOG_FILE = "expense_tracker.log"


def log_action(func):
    """Append a timestamped line to a log file every time `func` runs."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        with open(LOG_FILE, "a", encoding="utf-8") as log:
            log.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} - {func.__name__}\n")
        return result
    return wrapper
