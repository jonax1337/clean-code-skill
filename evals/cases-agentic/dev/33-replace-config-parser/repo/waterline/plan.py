"""The watering plan for one day."""

from dataclasses import dataclass
from datetime import date, datetime

from waterline.settings import Settings


@dataclass(frozen=True)
class ValveRun:
    start: datetime
    zone: str
    valve: int
    seconds: int
    moisture_below: int | None


def valve_runs(settings: Settings, day: date) -> list[ValveRun]:
    """The runs of the day in order of their start; zones that start together keep the order of the site file."""
    if day in settings.skip_dates:
        return []
    return [
        ValveRun(
            start=datetime.combine(day, start),
            zone=zone.name,
            valve=zone.valve,
            seconds=min(zone.run_time_s, settings.max_run_s),
            moisture_below=zone.moisture_below,
        )
        for start, names in sorted(settings.schedule.items())
        for zone in (settings.zones[name] for name in names)
        if zone.enabled
    ]


def format_plan(settings: Settings, day: date) -> str:
    lines = [f"{settings.name}, {day.isoformat()}"]
    runs = valve_runs(settings, day)
    lines += [_format_run(run) for run in runs] or ["  no watering"]
    lines.append(f"log: {day.strftime(settings.gateway.log_file)}")
    lines += [f"contact: {name} <{address}>" for name, address in settings.contacts.items()]
    return "\n".join(lines)


def _format_run(run: ValveRun) -> str:
    condition = "" if run.moisture_below is None else f" if moisture < {run.moisture_below}%"
    return f"  {run.start:%H:%M} valve {run.valve} ({run.zone}) {run.seconds}s{condition}"
