"""The settings of one site, checked and typed."""

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, time
from pathlib import Path

from waterline.config import Config, load

ZONE_PREFIX = "zone "
PERCENT = re.compile(r"(\d{1,3})%")


@dataclass(frozen=True)
class Zone:
    name: str
    valve: int
    run_time_s: int
    moisture_below: int | None
    enabled: bool


@dataclass(frozen=True)
class Gateway:
    url: str
    token: str
    log_file: str


@dataclass(frozen=True)
class Settings:
    name: str
    gateway: Gateway
    max_run_s: int
    skip_dates: frozenset[date]
    zones: dict[str, Zone]
    schedule: dict[time, list[str]]
    contacts: dict[str, str]


def load_settings(path: Path, env: Mapping[str, str] = os.environ) -> Settings:
    return settings_from(load(path, env))


def settings_from(config: Config) -> Settings:
    zones = {
        section.removeprefix(ZONE_PREFIX): _zone(config, section)
        for section in config.sections()
        if section.startswith(ZONE_PREFIX)
    }
    return Settings(
        name=config.get("site", "name"),
        gateway=Gateway(
            url=config.get("gateway", "url"),
            token=config.get("gateway", "token"),
            log_file=config.get("gateway", "log_file"),
        ),
        max_run_s=config.get_duration("limits", "max_run"),
        skip_dates=_skip_dates(config),
        zones=zones,
        schedule=_schedule(config, zones),
        contacts=dict(config.items("contacts")),
    )


def _zone(config: Config, section: str) -> Zone:
    return Zone(
        name=section.removeprefix(ZONE_PREFIX),
        valve=config.get_int(section, "valve"),
        run_time_s=config.get_duration(section, "run_time"),
        moisture_below=_percent(config, section, "moisture_below"),
        enabled=config.get_bool(section, "enabled", default="yes"),
    )


def _percent(config: Config, section: str, key: str) -> int | None:
    value = config.get(section, key, default="")
    if not value:
        return None
    match = PERCENT.fullmatch(value)
    if match is None:
        raise config.error(section, key, f"expected a percentage such as 35%, got {value!r}")
    return int(match[1])


def _skip_dates(config: Config) -> frozenset[date]:
    days = config.get_list("site", "skip_dates")
    try:
        return frozenset(date.fromisoformat(day) for day in days)
    except ValueError as error:
        raise config.error("site", "skip_dates", str(error)) from error


def _schedule(config: Config, zones: dict[str, Zone]) -> dict[time, list[str]]:
    schedule = {}
    for start, _ in config.items("schedule"):
        try:
            start_time = time.fromisoformat(start)
        except ValueError:
            raise config.error("schedule", start, "expected a start time such as 06:30") from None
        names = config.get_list("schedule", start)
        for name in names:
            if name not in zones:
                raise config.error("schedule", start, f"there is no zone {name!r}")
        schedule[start_time] = names
    return schedule
