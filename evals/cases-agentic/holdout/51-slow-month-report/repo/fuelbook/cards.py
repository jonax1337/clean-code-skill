from datetime import date

from fuelbook.models import Assignment


class CardRegister:
    """Knows which vehicle a card belonged to on any day."""

    def __init__(self) -> None:
        self._assignments: list[Assignment] = []

    def add(self, assignment: Assignment) -> None:
        self._assignments.append(assignment)

    def assignment_on(self, card: str, day: date) -> Assignment | None:
        current = None
        for assignment in self._assignments:
            if assignment.card != card or assignment.since > day:
                continue
            if current is None or assignment.since >= current.since:
                current = assignment
        return current
