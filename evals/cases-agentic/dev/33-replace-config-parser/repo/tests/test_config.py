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
