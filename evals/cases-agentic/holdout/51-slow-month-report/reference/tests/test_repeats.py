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


def test_a_transaction_is_only_compared_with_kept_ones():
    transactions = [
        transaction("T-1", "2026-03-02T08:00"),
        transaction("T-2", "2026-03-02T08:08"),
        transaction("T-3", "2026-03-02T08:16"),
    ]

    kept, repeats = split_repeats(transactions)

    assert (ids(kept), ids(repeats)) == (["T-1", "T-3"], ["T-2"])


def test_of_two_transactions_delivered_out_of_order_the_first_delivered_is_kept():
    transactions = [
        transaction("T-1", "2026-03-02T12:00", litres="40.0"),
        transaction("T-2", "2026-03-02T08:05"),
        transaction("T-3", "2026-03-02T11:55"),
    ]

    kept, repeats = split_repeats(transactions)

    assert (ids(kept), ids(repeats)) == (["T-1", "T-2"], ["T-3"])
