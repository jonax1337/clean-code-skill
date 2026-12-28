"""Compares the report of a customer with a bit of everything with the output of the original code."""

from pathlib import Path

import pytest
from hidden_support import report

DATA = Path(__file__).parent / "mixed_customer"


@pytest.mark.parametrize("month", ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05"])
def test_the_output_is_the_same_as_before(month):
    assert report(DATA, month) == (DATA / f"expected-{month}.txt").read_text(encoding="utf-8")
