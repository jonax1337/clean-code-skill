from pathlib import Path

from waterline.cli import main

SITES = Path(__file__).resolve().parent.parent / "sites"
GLASSHOUSE = """\
[gateway]
url = https://valves.waterline.example/v1
token = ***
log_file = valves-%Y-%m-%d.csv

[limits]
max_run = 45m

[contacts]
Office = office@waterline.example
Zoë = zoe@glasshouse.example

[site]
name = Glasshouse
skip_dates = 2026-12-24, 2026-12-25,
  2026-12-26

[zone North Bed]
valve = 1
run_time = 12m
moisture_below = 35%

[zone Herbs]
valve = 2
run_time = 90s

[zone Propagation]
valve = 5
run_time = 1h30m
enabled = no

[schedule]
06:30 = North Bed, Herbs
18:00 = Herbs
"""


def blocks(text):
    """The sections of `show` with their lines; the order of the sections has no meaning in an INI file."""
    return sorted(block.splitlines() for block in text.strip().split("\n\n"))


def test_show_prints_the_resolved_site_file(capsys, monkeypatch):
    monkeypatch.setenv("WATERLINE_TOKEN", "t")

    assert main(["show", str(SITES / "glasshouse.ini")]) == 0

    assert blocks(capsys.readouterr().out) == blocks(GLASSHOUSE)


def test_plan_of_a_shipped_site(capsys, monkeypatch):
    monkeypatch.delenv("WATERLINE_TOKEN", raising=False)
    monkeypatch.setenv("ORCHARD_TOKEN", "t")

    assert main(["plan", str(SITES / "orchard.ini"), "--date", "2026-07-01"]) == 0

    assert capsys.readouterr().out.splitlines() == [
        "Orchard, 2026-07-01",
        "  05:15 valve 11 (Pears) 1800s",
        "  05:45 valve 12 (Quinces) 1200s if moisture < 40%",
        "log: valves-2026-07-01.csv",
        "contact: Office <office@waterline.example>",
        "contact: Mia <mia@orchard.example>",
    ]
