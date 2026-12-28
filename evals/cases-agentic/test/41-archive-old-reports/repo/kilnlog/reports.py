import csv
import io
import re
from dataclasses import dataclass
from datetime import date

from kilnlog.errors import InvalidReport

REPORT_NAME = re.compile(r"(\d{4}-\d{2}-\d{2})-(\d{4})\.csv")
MINUTES_PER_HOUR = 60


@dataclass(frozen=True, order=True)
class ReportId:
    """Identifies a report of one kiln: the day of the firing and its running number."""

    day: date
    firing: int

    @classmethod
    def from_name(cls, name: str) -> "ReportId | None":
        """The id for a report's file name, or None if it is not the name of a report."""
        match = REPORT_NAME.fullmatch(name)
        if match is None:
            return None
        try:
            return cls(date.fromisoformat(match[1]), int(match[2]))
        except ValueError:
            return None

    @property
    def name(self) -> str:
        return f"{self.day.isoformat()}-{self.firing:04d}.csv"

    @property
    def month(self) -> str:
        return f"{self.day:%Y-%m}"


@dataclass(frozen=True)
class Sample:
    minute: int
    temperature_c: float
    power_kw: float


def parse_samples(content: bytes) -> list[Sample]:
    rows = csv.DictReader(io.StringIO(content.decode("utf-8")))
    try:
        return [
            Sample(int(row["minute"]), float(row["temperature_c"]), float(row["power_kw"])) for row in rows
        ]
    except (KeyError, TypeError, ValueError) as error:
        raise InvalidReport(f"not a firing report: {error}") from error


def energy_kwh(samples: list[Sample]) -> float:
    """Energy used in a firing; each sample's power applies until the next sample."""
    return sum(
        current.power_kw * (following.minute - current.minute) / MINUTES_PER_HOUR
        for current, following in zip(samples, samples[1:])
    )
