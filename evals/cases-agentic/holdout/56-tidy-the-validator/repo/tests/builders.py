from datetime import date
from typing import Any

from regattadesk.models import BoatClass, Regatta

CLASSES = [
    BoatClass("Teal", crew_size=2, min_skipper_age=16, min_crew_age=12, needs_certificate=True),
    BoatClass("Heron", crew_size=3, min_skipper_age=18, min_crew_age=14, max_crew_weight_kg=240),
    BoatClass("Wren", crew_size=1, min_skipper_age=9, min_crew_age=9),
]


def make_regatta(**changes: Any) -> Regatta:
    values = {
        "name": "Lakeside Cup",
        "level": "club",
        "start": date(2026, 6, 12),
        "end": date(2026, 6, 14),
        "entry_deadline": date(2026, 5, 31),
        "fee_cents": 9000,
        "late_fee_cents": 2500,
        "classes": {boat_class.name: boat_class for boat_class in CLASSES},
    }
    return Regatta(**{**values, **changes})


def make_person(**changes: Any) -> dict[str, Any]:
    person = {"name": "Joost Vael", "birth_date": "1994-11-02", "licence": "NL-118230", "weight_kg": 78}
    return {**person, **changes}


def make_entry(**changes: Any) -> dict[str, Any]:
    """A Teal entry without any problem."""
    entry = {
        "class": "Teal",
        "sail_number": "NED412",
        "received": "2026-05-02",
        "paid_cents": 9000,
        "skipper": make_person(name="Mara Lind", birth_date="1991-03-14", licence="NL-204417", weight_kg=71),
        "crew": [make_person()],
        "contact": {"phone": "+31 20 555 0101", "email": None},
        "certificate": {"number": "T-88", "valid_until": "2027-01-31"},
    }
    return {**entry, **changes}
