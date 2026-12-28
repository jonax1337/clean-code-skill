from bisect import bisect_right, insort
from collections import defaultdict
from datetime import date

from fuelbook.models import Assignment


class CardRegister:
    """Knows which vehicle a card belonged to on any day."""

    def __init__(self) -> None:
        self._by_card: defaultdict[str, list[Assignment]] = defaultdict(list)

    def add(self, assignment: Assignment) -> None:
        # insort places equal days after each other, so a correction comes after the row it corrects.
        insort(self._by_card[assignment.card], assignment, key=_since)

    def assignment_on(self, card: str, day: date) -> Assignment | None:
        history = self._by_card.get(card, [])
        started = bisect_right(history, day, key=_since)
        return history[started - 1] if started else None


def _since(assignment: Assignment) -> date:
    return assignment.since
