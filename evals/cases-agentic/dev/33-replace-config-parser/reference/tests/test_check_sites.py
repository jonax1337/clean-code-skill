import runpy
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_sites.py"


def test_every_shipped_site_loads_without_tokens(monkeypatch, capsys):
    monkeypatch.delenv("WATERLINE_TOKEN", raising=False)
    monkeypatch.delenv("ORCHARD_TOKEN", raising=False)

    status = runpy.run_path(str(SCRIPT))["main"]()

    assert status == 0, capsys.readouterr().out
