from collections.abc import Callable
from pathlib import Path

import pytest

from propstore.cli import main


@pytest.fixture
def stock_file(tmp_path: Path) -> Path:
    return tmp_path / "stock.json"


@pytest.fixture
def propstore(stock_file: Path, capsys: pytest.CaptureFixture[str]) -> Callable[..., list[str]]:
    """Runs a command that has to succeed on the test's inventory file and returns the lines it prints."""

    def run(*args: str) -> list[str]:
        assert main(["--file", str(stock_file), *args]) == 0
        return capsys.readouterr().out.splitlines()

    return run
