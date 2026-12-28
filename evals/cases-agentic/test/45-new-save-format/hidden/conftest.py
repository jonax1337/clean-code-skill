import json
from pathlib import Path

import pytest

from propstore.cli import main


class Store:
    """An inventory file and the command line that works on it. Every command reads the file afresh."""

    def __init__(self, path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self.path = path
        self._capsys = capsys

    def write(self, document: object) -> bytes:
        self.path.write_text(json.dumps(document, indent=1), encoding="utf-8")
        return self.path.read_bytes()

    def run(self, *args: str) -> list[str]:
        """The printed lines, sorted: the order of the lines of one prop is not specified."""
        code = main(["--file", str(self.path), *args])
        captured = self._capsys.readouterr()
        assert code == 0, f"{args} failed: {captured.err}"
        return sorted(captured.out.splitlines())

    def try_to(self, *args: str) -> bool:
        """Whether the command succeeded; a mistake may be reported the way the CLI or argparse does."""
        try:
            code = main(["--file", str(self.path), *args])
        except SystemExit as exit_:
            code = exit_.code
        message = self._capsys.readouterr().err.strip()
        assert code in (0, None) or message, f"{args} failed without a message"
        return code in (0, None)

    def fails(self, *args: str) -> None:
        assert not self.try_to(*args), f"{args} should have failed"


@pytest.fixture
def store(tmp_path, capsys):
    return Store(tmp_path / "stock.json", capsys)
