"""Reports for large customers, each large in another way. Limits leave a linear solution ample room."""

from datetime import datetime, timedelta

from hidden_support import ids, report, work_limit, write_customer

START = datetime(2026, 1, 1)
STEPS_PER_ROW = 700


def purchases(count: int, cards: int, sites: int):
    """Purchases spread evenly over the first three months of 2026."""
    gap = timedelta(days=90) / count
    for number in range(count):
        time = (START + gap * number).isoformat(timespec="seconds")
        litres = f"{20 + number % 37}.{number % 89:02}"
        yield f"T-{number}", time, f"C-{number % cards}", f"S-{number % sites}", "diesel", litres, "61.70"


def assert_reported_within_limit(folder, rows: int) -> None:
    with work_limit(rows * STEPS_PER_ROW):
        text = report(folder)
    assert len(ids(text)) > 1000
    assert "Repeated transactions ignored: 0" in text


def test_many_transactions(tmp_path):
    cards = [(f"C-{n}", "2025-01-01", f"VAN-{n}", "deliveries") for n in range(300)]
    discounts = [("*", "diesel", "2025-01-01", "", "2")]
    write_customer(tmp_path, purchases(12_000, cards=300, sites=40), cards, discounts)

    assert_reported_within_limit(tmp_path, 12_000)


def test_many_cards_and_vehicles(tmp_path):
    cards = [
        (f"C-{n}", since, f"VAN-{n}", "deliveries")
        for since in ("2025-01-01", "2026-02-01")
        for n in range(6_000)
    ]
    write_customer(tmp_path, purchases(6_000, cards=6_000, sites=40), cards)

    assert_reported_within_limit(tmp_path, 18_000)


def test_many_vehicles_with_transactions_in_the_month(tmp_path):
    cards = [(f"C-{n}", "2025-01-01", f"VAN-{n}", "deliveries") for n in range(6_000)]
    write_customer(tmp_path, purchases(12_000, cards=6_000, sites=40), cards)

    assert_reported_within_limit(tmp_path, 18_000)


def test_many_discount_rules(tmp_path):
    cards = [(f"C-{n}", "2025-01-01", f"VAN-{n}", "deliveries") for n in range(50)]
    discounts = [
        (f"S-{n}", product, "2025-01-01", "", "2") for product in ("petrol", "diesel") for n in range(4_000)
    ]
    # Only 100 sites are visited, so going through the list once per site and product is fine, too.
    write_customer(tmp_path, purchases(6_000, cards=50, sites=100), cards, discounts)

    assert_reported_within_limit(tmp_path, 14_000)
