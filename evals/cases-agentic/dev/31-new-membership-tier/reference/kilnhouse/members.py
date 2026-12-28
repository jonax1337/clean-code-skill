import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

CASUAL = "casual"
REGULAR = "regular"
ASSOCIATE = "associate"
RESIDENT = "resident"

TIERS = {CASUAL, REGULAR, ASSOCIATE, RESIDENT}


@dataclass(frozen=True)
class Member:
    name: str
    tier: str
    joined: date
    active: bool = True

    def __post_init__(self) -> None:
        if self.tier not in TIERS:
            raise ValueError(f"unknown membership tier {self.tier!r} for {self.name}")

    @classmethod
    def from_json(cls, entry: dict[str, Any]) -> "Member":
        return cls(entry["name"], entry["tier"], date.fromisoformat(entry["joined"]), entry["active"])

    def to_json(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "tier": self.tier,
            "joined": self.joined.isoformat(),
            "active": self.active,
        }


def load_members(path: Path) -> list[Member]:
    return [Member.from_json(entry) for entry in json.loads(path.read_text(encoding="utf-8"))]


def save_members(path: Path, members: list[Member]) -> None:
    entries = [member.to_json() for member in members]
    path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
