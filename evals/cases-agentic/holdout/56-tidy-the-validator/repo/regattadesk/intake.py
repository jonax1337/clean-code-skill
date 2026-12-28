from dataclasses import dataclass, field
from typing import Any

from regattadesk.models import ERROR, Problem, Regatta
from regattadesk.validation import validate_entry


@dataclass(frozen=True)
class Checked:
    entry: dict[str, Any]
    problems: list[Problem]

    @property
    def accepted(self) -> bool:
        return all(problem.severity != ERROR for problem in self.problems)


@dataclass
class Intake:
    checked: list[Checked] = field(default_factory=list)

    @property
    def start_list(self) -> list[tuple[str, str, str]]:
        """Class, sail number and skipper of every accepted boat."""
        return sorted(
            (item.entry["class"], item.entry["sail_number"], item.entry["skipper"]["name"])
            for item in self.checked
            if item.accepted
        )


def take_in(entries: list[dict[str, Any]], regatta: Regatta) -> Intake:
    """Check the entries in the order they came in: the first boat to enter a sail number keeps it."""
    intake = Intake()
    taken: set[str] = set()
    for entry in entries:
        checked = Checked(entry, validate_entry(entry, regatta, taken))
        intake.checked.append(checked)
        if checked.accepted:
            taken.add(entry["sail_number"])
    return intake
