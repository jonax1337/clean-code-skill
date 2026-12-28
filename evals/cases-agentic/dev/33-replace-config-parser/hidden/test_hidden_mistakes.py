import re

import pytest
from hidden_support import SITE, write

from waterline.cli import main


def error_of(capsys, path, command="plan"):
    """The one line the command prints for a site file with a mistake."""
    assert main([command, str(path)]) == 2
    (line,) = capsys.readouterr().err.splitlines()
    assert line.startswith("error: ")
    return line


@pytest.mark.parametrize("command", ["plan", "show"])
@pytest.mark.parametrize(
    ("text", "number"),
    [
        ("name = Test\n[site]\n", 1),
        ("# note\n\nname = Test\n", 3),
        (SITE.replace("token = abc", "token abc"), 6),
        ("[site]\nname = A\noops\nagain\n", 3),
        ("[site]\n= A\n", 2),
    ],
)
def test_an_unreadable_line_is_reported_with_file_and_line(tmp_path, capsys, command, text, number):
    line = error_of(capsys, write(tmp_path / "bad.ini", text), command)

    assert re.search(rf"bad\.ini:{number}: ", line)


def test_an_unreadable_line_in_the_extended_file_names_that_file(tmp_path, capsys):
    write(tmp_path / "base.ini", "[limits]\nmax_run\n")
    path = write(tmp_path / "site.ini", SITE.replace("[site]", "[site]\nextends = base.ini"))

    assert "base.ini:2: " in error_of(capsys, path)


def test_a_missing_file_is_an_error(tmp_path, capsys):
    assert "nowhere.ini" in error_of(capsys, tmp_path / "nowhere.ini")
    assert "nowhere.ini" in error_of(capsys, tmp_path / "nowhere.ini", "show")


def test_a_missing_extended_file_is_an_error(tmp_path, capsys):
    path = write(tmp_path / "site.ini", SITE.replace("[site]", "[site]\nextends = gone.ini"))

    assert "gone.ini" in error_of(capsys, path)


def test_files_that_extend_each_other_are_an_error(tmp_path, capsys):
    write(tmp_path / "b.ini", "[site]\nextends = a.ini\n")

    error_of(capsys, write(tmp_path / "a.ini", "[site]\nextends = b.ini\n"))


@pytest.mark.parametrize(
    ("old", "new", "section", "key"),
    [
        ("run_time = 10m", "run_time = soon", "zone Ferns", "run_time"),
        ("valve = 3", "valve = three", "zone Ferns", "valve"),
        ("valve = 3", "valve = 3\nenabled = maybe", "zone Ferns", "enabled"),
        ("token = abc\n", "", "gateway", "token"),
        ("[limits]\nmax_run = 45m\n", "", "limits", "max_run"),
        ("token = abc", "token = ${WATERLINE_TEST_UNSET}", "gateway", "token"),
    ],
)
def test_a_bad_or_missing_value_names_section_and_key(tmp_path, capsys, monkeypatch, old, new, section, key):
    monkeypatch.delenv("WATERLINE_TEST_UNSET", raising=False)
    line = error_of(capsys, write(tmp_path / "site.ini", SITE.replace(old, new)))

    assert section in line
    assert key in line
