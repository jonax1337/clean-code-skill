from datetime import date, time

from waterline.plan import format_plan, valve_runs
from waterline.settings import Gateway, Settings, Zone

DAY = date(2026, 7, 1)


def make_settings(**overrides):
    values = {
        "name": "Test Site",
        "gateway": Gateway("https://valves.test.example", "abc", "valves-%m-%d.csv"),
        "max_run_s": 900,
        "skip_dates": frozenset(),
        "zones": {
            "Ferns": Zone("Ferns", 3, 600, 30, enabled=True),
            "Moss": Zone("Moss", 4, 3600, None, enabled=True),
        },
        "schedule": {time(18): ["Moss"], time(6, 30): ["Ferns", "Moss"]},
        "contacts": {"Mia": "mia@test.example"},
    }
    return Settings(**{**values, **overrides})


def test_runs_are_in_order_of_their_start():
    runs = valve_runs(make_settings(), DAY)

    assert [(run.start.time(), run.zone) for run in runs] == [
        (time(6, 30), "Ferns"),
        (time(6, 30), "Moss"),
        (time(18), "Moss"),
    ]


def test_a_run_is_cut_at_the_limit():
    assert [run.seconds for run in valve_runs(make_settings(), DAY)] == [600, 900, 900]


def test_disabled_zones_are_left_out():
    zones = {
        "Ferns": Zone("Ferns", 3, 600, 30, enabled=False),
        "Moss": Zone("Moss", 4, 60, None, enabled=True),
    }

    assert {run.zone for run in valve_runs(make_settings(zones=zones), DAY)} == {"Moss"}


def test_no_runs_on_a_skipped_day():
    settings = make_settings(skip_dates=frozenset({DAY}))

    assert valve_runs(settings, DAY) == []
    assert "no watering" in format_plan(settings, DAY)


def test_format_plan():
    assert format_plan(make_settings(), DAY).splitlines() == [
        "Test Site, 2026-07-01",
        "  06:30 valve 3 (Ferns) 600s if moisture < 30%",
        "  06:30 valve 4 (Moss) 900s",
        "  18:00 valve 4 (Moss) 900s",
        "log: valves-07-01.csv",
        "contact: Mia <mia@test.example>",
    ]
