from fuelbook.repeats import split_repeats
from tests.builders import transaction


def ids(transactions):
    return [transaction.id for transaction in transactions]


def test_a_transaction_sent_again_within_the_window_is_a_repeat():
    first = transaction("T-1", "2026-03-02T08:00")
    again = transaction("T-2", "2026-03-02T08:10")

    kept, repeats = split_repeats([first, again])

    assert (ids(kept), ids(repeats)) == (["T-1"], ["T-2"])


def test_the_same_purchase_later_that_day_is_kept():
    kept, repeats = split_repeats(
        [transaction("T-1", "2026-03-02T08:00"), transaction("T-2", "2026-03-02T08:11")]
    )

    assert (ids(kept), ids(repeats)) == (["T-1", "T-2"], [])


def test_transactions_that_differ_in_card_site_product_or_litres_are_kept():
    transactions = [
        transaction("T-1"),
        transaction("T-2", card="C-02"),
        transaction("T-3", site="S-2"),
        transaction("T-4", product="adblue"),
        transaction("T-5", litres="40.01"),
    ]

    kept, _ = split_repeats(transactions)

    assert kept == transactions
