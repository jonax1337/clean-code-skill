from datetime import date
from typing import Any

from regattadesk.models import BoatClass, Regatta
from regattadesk.validation import validate_entry

CLASSES = [
    BoatClass("Teal", crew_size=2, min_skipper_age=16, min_crew_age=12, needs_certificate=True),
    BoatClass("Heron", crew_size=3, min_skipper_age=18, min_crew_age=14, max_crew_weight_kg=240),
    BoatClass("Wren", crew_size=1, min_skipper_age=9, min_crew_age=9),
    BoatClass("Dory", crew_size=2, min_skipper_age=16, min_crew_age=12, max_crew_weight_kg=140, needs_certificate=True),
]


def regatta(level: str = "club", fee_cents: int = 8000) -> Regatta:
    return Regatta(
        name="Harbour Week",
        level=level,
        start=date(2026, 7, 3),
        end=date(2026, 7, 5),
        entry_deadline=date(2026, 6, 15),
        fee_cents=fee_cents,
        late_fee_cents=1500,
        classes={boat_class.name: boat_class for boat_class in CLASSES},
    )


def person(licence: str | None = "SE-300001", **changes: Any) -> dict[str, Any]:
    return {"name": "Tove Aske", "birth_date": "1990-04-04", "licence": licence, "weight_kg": 75, **changes}


def entry(class_name: str = "Teal", **changes: Any) -> dict[str, Any]:
    """An entry without problems at club level."""
    size = {"Teal": 2, "Heron": 3, "Wren": 1, "Dory": 2}.get(class_name, 1)
    return {
        "class": class_name,
        "sail_number": "SWE31",
        "received": "2026-06-01",
        "paid_cents": 8000,
        "skipper": person("SE-200001", name="Runa Holt"),
        "crew": [person(f"SE-30000{number}") for number in range(1, size)],
        "contact": {"phone": "+46 8 555 0101", "email": "runa@example.org"},
        "certificate": {"number": "C-5", "valid_until": "2026-12-31"},
        **changes,
    }


def as_tuples(problems) -> list[tuple[str, str, str, str]]:
    return [(problem.severity, problem.code, problem.field, problem.message) for problem in problems]


def found(raw: dict[str, Any], level: str = "club", taken=()) -> list[tuple[str, str]]:
    """Code and field of every problem."""
    return [(problem.code, problem.field) for problem in validate_entry(raw, regatta(level), taken)]
