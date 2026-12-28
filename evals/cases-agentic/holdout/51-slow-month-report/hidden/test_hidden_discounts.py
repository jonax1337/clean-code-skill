import pytest
from hidden_support import report, section, write_customer

CARDS = [("C-1", "2026-01-01", "VAN-1", "deliveries")]
ALWAYS = ("2026-01-01", "")
UNTIL_FEBRUARY = ("2026-01-01", "2026-02-28")
UNTIL_MARCH = ("2026-01-01", "2026-03-31")


@pytest.mark.parametrize(
    ("rules", "net"),
    [
        ([("*", "*", *ALWAYS, "1"), ("S-1", "diesel", *ALWAYS, "9")], "99.00"),
        ([("*", "diesel", *ALWAYS, "2"), ("S-1", "*", *ALWAYS, "9")], "98.00"),
        ([("S-1", "*", *ALWAYS, "3"), ("*", "diesel", *ALWAYS, "9")], "97.00"),
        ([("S-1", "diesel", *ALWAYS, "4"), ("S-1", "diesel", *ALWAYS, "9")], "96.00"),
        ([("S-1", "diesel", *UNTIL_FEBRUARY, "9"), ("*", "*", *ALWAYS, "5")], "95.00"),
        ([("S-1", "diesel", *UNTIL_FEBRUARY, "9"), ("S-1", "diesel", *ALWAYS, "6")], "94.00"),
        ([("S-1", "diesel", *UNTIL_MARCH, "7"), ("S-1", "diesel", *ALWAYS, "9")], "93.00"),
        ([("S-2", "*", *ALWAYS, "9"), ("*", "petrol", *ALWAYS, "9")], "100.00"),
        ([("S-1", "diesel", *ALWAYS, "0"), ("*", "*", *ALWAYS, "9")], "100.00"),
    ],
)
def test_the_first_rule_in_the_list_that_applies_counts(tmp_path, rules, net):
    rows = [("T-1", "2026-03-02T08:00", "C-1", "S-1", "diesel", "40.00", "100.00")]

    text = report(write_customer(tmp_path, rows, CARDS, rules))

    assert section(text, "VAN-1").endswith(f"total 40.00 l, {net}")
