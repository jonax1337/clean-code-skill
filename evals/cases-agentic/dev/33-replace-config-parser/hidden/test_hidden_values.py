from datetime import date

import pytest
from hidden_support import SITE, settings_of


def test_percent_signs_are_plain_text(tmp_path):
    text = SITE.replace("valves.csv", "valves-%Y-%m-%d.csv").replace("valve = 3", "valve = 3\nmoisture_below = 35%")
    settings = settings_of(tmp_path, text)

    assert settings.gateway.log_file == "valves-%Y-%m-%d.csv"
    assert settings.zones["Ferns"].moisture_below == 35


def test_comments_after_a_value_are_dropped(tmp_path):
    text = SITE.replace("max_run = 45m", "max_run = 45m   # pumps\n# a line of its own")

    assert settings_of(tmp_path, text).max_run_s == 2700


def test_a_hash_inside_a_word_is_not_a_comment(tmp_path):
    text = SITE.replace("https://valves.test.example", "https://valves.test.example/#a=b:c")

    assert settings_of(tmp_path, text).gateway.url == "https://valves.test.example/#a=b:c"


def test_an_indented_line_continues_the_value(tmp_path):
    text = SITE.replace("name = Test Site", "name = Test Site\nskip_dates = 2026-12-24,\n  2026-12-25")

    assert settings_of(tmp_path, text).skip_dates == {date(2026, 12, 24), date(2026, 12, 25)}


@pytest.mark.parametrize(("written", "enabled"), [("yes", True), ("No", False), ("off", False), ("true", True)])
def test_enabled(tmp_path, written, enabled):
    text = SITE.replace("valve = 3", f"valve = 3\nenabled = {written}")

    assert settings_of(tmp_path, text).zones["Ferns"].enabled is enabled
