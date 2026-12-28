import pytest

from waterline.config import ConfigError, load


def write(path, text):
    path.write_text(text, encoding="utf-8")
    return path


def test_reads_sections_and_keys(tmp_path):
    path = write(tmp_path / "a.ini", "[site]\nname = Test\n\n[limits]\nmax_run = 10m\n")

    config = load(path, env={})

    assert config.sections() == ["site", "limits"]
    assert config.items("site") == [("name", "Test")]


def test_ignores_comments(tmp_path):
    path = write(tmp_path / "a.ini", "# a site\n[site]\nname = Test  # for now\n")

    assert load(path, env={}).get("site", "name") == "Test"


def test_extends_another_file_and_overrides_it(tmp_path):
    write(tmp_path / "base.ini", "[limits]\nmax_run = 10m\nmin_run = 1m\n")
    path = write(tmp_path / "a.ini", "[site]\nextends = base.ini\n[limits]\nmax_run = 5m\n")

    config = load(path, env={})

    assert config.items("limits") == [("max_run", "5m"), ("min_run", "1m")]


def test_a_file_cannot_extend_itself(tmp_path):
    path = write(tmp_path / "a.ini", "[site]\nextends = a.ini\n")

    with pytest.raises(ConfigError, match="extends itself"):
        load(path, env={})


def test_fills_in_environment_variables(tmp_path):
    path = write(tmp_path / "a.ini", "[gateway]\ntoken = ${TOKEN}\n")

    assert load(path, env={"TOKEN": "s3cret"}).get("gateway", "token") == "s3cret"


def test_missing_environment_variable_is_an_error(tmp_path):
    path = write(tmp_path / "a.ini", "[gateway]\ntoken = ${TOKEN}\n")

    with pytest.raises(ConfigError, match=r"\[gateway\] token: .*TOKEN"):
        load(path, env={})


def test_unreadable_line_is_reported_with_its_number(tmp_path):
    path = write(tmp_path / "a.ini", "[site]\nname = Test\noops\n")

    with pytest.raises(ConfigError, match=r"a\.ini:3: "):
        load(path, env={})


@pytest.mark.parametrize(("text", "seconds"), [("45s", 45), ("12m", 720), ("2h", 7200), ("1h30m", 5400)])
def test_durations(tmp_path, text, seconds):
    path = write(tmp_path / "a.ini", f"[limits]\nmax_run = {text}\n")

    assert load(path, env={}).get_duration("limits", "max_run") == seconds


def test_keys_keep_their_case_and_may_contain_a_colon(tmp_path):
    path = write(tmp_path / "a.ini", "[contacts]\nZoë = z@test.example\n[schedule]\n06:30 = Ferns\n")

    config = load(path, env={})

    assert config.items("contacts") == [("Zoë", "z@test.example")]
    assert config.items("schedule") == [("06:30", "Ferns")]


def test_percent_signs_are_plain_text(tmp_path):
    path = write(tmp_path / "a.ini", "[gateway]\nlog_file = valves-%Y.csv\n[zone A]\nmoisture_below = 35%\n")

    config = load(path, env={})

    assert config.get("gateway", "log_file") == "valves-%Y.csv"
    assert config.get("zone A", "moisture_below") == "35%"


def test_the_last_of_two_equal_keys_wins(tmp_path):
    path = write(tmp_path / "a.ini", "[zone A]\nvalve = 1\nrun_time = 9m\nrun_time = 5m\n[zone A]\nvalve = 2\n")

    assert load(path, env={}).items("zone A") == [("valve", "2"), ("run_time", "5m")]


def test_an_indented_line_continues_the_value(tmp_path):
    path = write(tmp_path / "a.ini", "[site]\nskip_dates = 2026-12-24,\n  2026-12-25\n")

    assert load(path, env={}).get_list("site", "skip_dates") == ["2026-12-24", "2026-12-25"]


def test_a_variable_is_inserted_character_for_character(tmp_path):
    path = write(tmp_path / "a.ini", "[gateway]\ntoken = ${TOKEN}\n")

    assert load(path, env={"TOKEN": "50% #${X}"}).get("gateway", "token") == "50% #${X}"


def test_an_overridden_variable_does_not_have_to_be_set(tmp_path):
    write(tmp_path / "base.ini", "[gateway]\ntoken = ${SHARED}\n")
    path = write(tmp_path / "a.ini", "[site]\nextends = base.ini\n[gateway]\ntoken = own\n")

    assert load(path, env={}).get("gateway", "token") == "own"


def test_an_unreadable_line_in_an_extended_file_names_that_file(tmp_path):
    write(tmp_path / "base.ini", "max_run = 5m\n")
    path = write(tmp_path / "a.ini", "[site]\nextends = base.ini\n")

    with pytest.raises(ConfigError, match=r"base\.ini:1: "):
        load(path, env={})


def test_a_missing_file_is_an_error(tmp_path):
    with pytest.raises(ConfigError, match=r"gone\.ini"):
        load(tmp_path / "gone.ini", env={})
