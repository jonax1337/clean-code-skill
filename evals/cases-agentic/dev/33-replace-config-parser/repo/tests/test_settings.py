from datetime import date, time

from waterline.settings import Gateway, Zone, load_settings

SITE = """\
[site]
name = Test Site
skip_dates = 2026-08-01, 2026-08-02

[gateway]
url = https://valves.test.example
token = abc
log_file = valves.csv

[limits]
max_run = 45m

[zone Ferns]
valve = 3
run_time = 10m

[zone Moss]
valve = 4
run_time = 30s
enabled = no

[schedule]
07 = Ferns, Moss
"""


def load(tmp_path):
    path = tmp_path / "site.ini"
    path.write_text(SITE, encoding="utf-8")
    return load_settings(path)


def test_reads_the_site_and_its_gateway(tmp_path):
    settings = load(tmp_path)

    assert settings.name == "Test Site"
    assert settings.gateway == Gateway("https://valves.test.example", "abc", "valves.csv")
    assert settings.max_run_s == 2700
    assert settings.skip_dates == {date(2026, 8, 1), date(2026, 8, 2)}


def test_reads_the_zones(tmp_path):
    assert load(tmp_path).zones == {
        "Ferns": Zone("Ferns", valve=3, run_time_s=600, moisture_below=None, enabled=True),
        "Moss": Zone("Moss", valve=4, run_time_s=30, moisture_below=None, enabled=False),
    }


def test_reads_the_schedule(tmp_path):
    assert load(tmp_path).schedule == {time(7): ["Ferns", "Moss"]}
