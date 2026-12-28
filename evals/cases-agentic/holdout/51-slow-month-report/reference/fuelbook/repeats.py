from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime, timedelta
from decimal import Decimal

from fuelbook.models import Transaction

RESEND_WINDOW = timedelta(minutes=10)


def split_repeats(transactions: Iterable[Transaction]) -> tuple[list[Transaction], list[Transaction]]:
    """Separate the transactions to bill from the ones a terminal sent again."""
    kept: list[Transaction] = []
    repeats: list[Transaction] = []
    kept_times: defaultdict[tuple[str, str, str, Decimal], list[datetime]] = defaultdict(list)
    for transaction in transactions:
        same_purchase = kept_times[
            transaction.card, transaction.site, transaction.product, transaction.litres
        ]
        if any(abs(transaction.time - time) <= RESEND_WINDOW for time in same_purchase):
            repeats.append(transaction)
        else:
            kept.append(transaction)
            same_purchase.append(transaction.time)
    return kept, repeats
