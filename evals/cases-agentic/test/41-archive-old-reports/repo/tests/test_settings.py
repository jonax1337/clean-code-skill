from kilnlog.settings import load_settings


def test_settings_are_read_relative_to_the_file(tmp_path):
    path = tmp_path / "kilnlog.toml"
    path.write_text('data_dir = "data"\n\n[housekeeping]\nstale_upload_days = 5\n', encoding="utf-8")

    settings = load_settings(path)

    assert settings.data_dir == tmp_path / "data"
    assert settings.stale_upload_days == 5
    assert settings.log_lines_kept == 5000
