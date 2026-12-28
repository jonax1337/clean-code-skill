from hidden_support import Studio, firing


def test_a_dry_run_says_what_it_would_do_and_changes_nothing(studio, tmp_path, capsys):
    assert Studio(tmp_path / "empty").nightly("2026-01-20", "--dry-run") == 0
    nothing_to_do = capsys.readouterr().out
    studio.archive("east", "2025-09", {"2025-09-01-0102.csv": firing(1)})
    studio.upload("east", "2025-09-10-0105.csv", firing(2))
    studio.upload("west", "2025-08-10-0050.csv", firing(3))
    before = studio.files()

    assert studio.nightly("2026-01-20", "--dry-run") == 0

    assert studio.files() == before
    assert capsys.readouterr().out != nothing_to_do
