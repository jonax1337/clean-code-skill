import json

import pytest

from regattadesk.cli import main
from tests.builders import make_entry

REGATTA = {
    "name": "Lakeside Cup",
    "level": "club",
    "start": "2026-06-12",
    "end": "2026-06-14",
    "entry_deadline": "2026-05-31",
    "fee_cents": 9000,
    "late_fee_cents": 2500,
    "classes": [
        {"name": "Teal", "crew_size": 2, "min_skipper_age": 16, "min_crew_age": 12, "needs_certificate": True}
    ],
}


@pytest.fixture
def run(tmp_path):
    def run_cli(entries, *options, regatta=REGATTA):
        (tmp_path / "regatta.json").write_text(json.dumps(regatta), encoding="utf-8")
        (tmp_path / "entries.json").write_text(json.dumps(entries), encoding="utf-8")
        return main([str(tmp_path / "regatta.json"), str(tmp_path / "entries.json"), *options])

    return run_cli


def test_exit_code_tells_whether_every_entry_was_accepted(run, capsys):
    assert run([make_entry()]) == 0
    assert run([make_entry(), make_entry(paid_cents=0)]) == 1
    assert "1 of 2 entries accepted" in capsys.readouterr().out


def test_letters_are_separated_by_a_rule(run, capsys):
    run([make_entry(), make_entry(crew=[])], "--letters")

    assert capsys.readouterr().out.count("\n---\n") == 1


def test_an_unknown_level_is_refused(run):
    with pytest.raises(ValueError, match="unknown regatta level: 'world'"):
        run([], regatta={**REGATTA, "level": "world"})
