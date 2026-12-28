"""Site files for the hidden tests, which use only `load_settings`, `load` and the command line."""

from waterline.settings import load_settings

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


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def settings_of(tmp_path, text, env=None):
    return load_settings(write(tmp_path / "site.ini", text), env or {})
