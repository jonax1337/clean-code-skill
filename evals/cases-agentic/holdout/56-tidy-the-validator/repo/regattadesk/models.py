from dataclasses import dataclass
from datetime import date

ERROR = "error"
WARNING = "warning"


@dataclass(frozen=True)
class BoatClass:
    name: str
    crew_size: int
    min_skipper_age: int
    min_crew_age: int
    max_crew_weight_kg: int | None = None
    needs_certificate: bool = False


@dataclass(frozen=True)
class Regatta:
    name: str
    level: str
    start: date
    end: date
    entry_deadline: date
    fee_cents: int
    late_fee_cents: int
    classes: dict[str, BoatClass]


@dataclass(frozen=True)
class Problem:
    severity: str
    code: str
    field: str
    message: str
