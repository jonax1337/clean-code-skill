import json
from datetime import date
from pathlib import Path
from typing import Any

from regattadesk.models import BoatClass, Regatta

LEVELS = ("club", "championship")


def load_regatta(path: Path) -> Regatta:
    return regatta_from_payload(json.loads(path.read_text(encoding="utf-8")))


def regatta_from_payload(payload: dict[str, Any]) -> Regatta:
    if payload["level"] not in LEVELS:
        raise ValueError(f"unknown regatta level: {payload['level']!r}")
    classes = [BoatClass(**item) for item in payload["classes"]]
    return Regatta(
        name=payload["name"],
        level=payload["level"],
        start=date.fromisoformat(payload["start"]),
        end=date.fromisoformat(payload["end"]),
        entry_deadline=date.fromisoformat(payload["entry_deadline"]),
        fee_cents=payload["fee_cents"],
        late_fee_cents=payload["late_fee_cents"],
        classes={boat_class.name: boat_class for boat_class in classes},
    )
