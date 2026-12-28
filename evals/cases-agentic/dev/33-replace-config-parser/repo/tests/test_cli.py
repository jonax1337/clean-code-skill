from waterline.cli import main

SITE = """\
[site]
name = Test Site

[gateway]
url = https://valves.test.example
token = abc
log_file = valves.csv

[limits]
max_run = 45m

[zone Ferns]
valve = 3
run_time = 10m

[schedule]
07 = Ferns
"""


def test_plan_prints_the_runs_of_the_day(tmp_path, capsys):
    path = tmp_path / "site.ini"
    path.write_text(SITE, encoding="utf-8")

    assert main(["plan", str(path), "--date", "2026-07-01"]) == 0

    assert capsys.readouterr().out.splitlines() == [
        "Test Site, 2026-07-01",
        "  07:00 valve 3 (Ferns) 600s",
        "log: valves.csv",
    ]


def test_show_masks_the_token(tmp_path, capsys):
    path = tmp_path / "site.ini"
    path.write_text(SITE, encoding="utf-8")

    assert main(["show", str(path)]) == 0

    out = capsys.readouterr().out
    assert "[zone Ferns]\nvalve = 3\nrun_time = 10m\n" in out
    assert "token = ***" in out


def test_a_bad_value_ends_with_status_2(tmp_path, capsys):
    path = tmp_path / "site.ini"
    path.write_text(SITE.replace("valve = 3", "valve = three"), encoding="utf-8")

    assert main(["plan", str(path)]) == 2

    assert "[zone Ferns] valve: " in capsys.readouterr().err
