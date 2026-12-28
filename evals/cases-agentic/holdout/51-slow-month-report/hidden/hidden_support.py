"""Runs the report through the command line, so the tests do not depend on how the modules are organised."""

import contextlib
import csv
import io
import re
import sys
from collections.abc import Iterator
from pathlib import Path

from fuelbook.cli import main

COLUMNS = {
    "transactions": ["id", "time", "card", "site", "product", "litres", "amount"],
    "cards": ["card", "since", "vehicle", "cost_centre"],
    "discounts": ["site", "product", "first_day", "last_day", "percent"],
}
ID = re.compile(r"\bT-\d+\b")


def report(folder: Path, month: str = "2026-03") -> str:
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert main([str(folder), month]) == 0
    return output.getvalue()


def write_customer(folder: Path, transactions, cards, discounts=()) -> Path:
    tables = {"transactions": transactions, "cards": cards, "discounts": discounts}
    for name, rows in tables.items():
        with (folder / f"{name}.csv").open("w", encoding="utf-8", newline="") as file:
            csv.writer(file, lineterminator="\n").writerows([COLUMNS[name], *rows])
    return folder


def ids(text: str) -> list[str]:
    return ID.findall(text)


def section(text: str, title: str) -> str:
    """The block of the report below this title line."""
    return next(block for block in text.split("\n\n") if block.splitlines()[0] == title)


class TooMuchWork(BaseException):
    """A BaseException, so that no `except Exception` hides it."""


@contextlib.contextmanager
def work_limit(limit: int) -> Iterator[None]:
    """Stop the code inside when it executes more than `limit` steps of Python code.

    Lines, loop iterations and function calls are counted, not seconds, so the machine makes no difference.
    """
    monitoring = sys.monitoring
    events = monitoring.events
    steps = 0

    def step(*_):
        nonlocal steps
        steps += 1
        if steps > limit:
            monitoring.set_events(tool, 0)
            raise TooMuchWork(f"more than {limit:,} steps")

    tool = next(number for number in range(6) if monitoring.get_tool(number) is None)
    monitoring.use_tool_id(tool, "work_limit")
    counted = (events.LINE, events.JUMP, events.PY_START, events.PY_RESUME)
    try:
        for event in counted:
            monitoring.register_callback(tool, event, step)
        monitoring.set_events(tool, sum(counted))
        yield
    finally:
        monitoring.set_events(tool, 0)
        for event in counted:
            monitoring.register_callback(tool, event, None)
        monitoring.free_tool_id(tool)
    print(f"{steps:,} of {limit:,} steps")
