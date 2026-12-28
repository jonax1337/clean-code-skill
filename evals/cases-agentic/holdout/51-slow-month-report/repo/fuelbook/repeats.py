from collections.abc import Iterable
from datetime import timedelta

from fuelbook.models import Transaction

RESEND_WINDOW = timedelta(minutes=10)


def split_repeats(transactions: Iterable[Transaction]) -> tuple[list[Transaction], list[Transaction]]:
    """Separate the transactions to bill from the ones a terminal sent again."""
    kept: list[Transaction] = []
    repeats: list[Transaction] = []
    for transaction in transactions:
        if any(_is_repeat(transaction, earlier) for earlier in kept):
            repeats.append(transaction)
        else:
            kept.append(transaction)
    return kept, repeats


def _is_repeat(transaction: Transaction, earlier: Transaction) -> bool:
    return (
        transaction.card == earlier.card
        and transaction.site == earlier.site
        and transaction.product == earlier.product
        and transaction.litres == earlier.litres
        and abs(transaction.time - earlier.time) <= RESEND_WINDOW
    )
