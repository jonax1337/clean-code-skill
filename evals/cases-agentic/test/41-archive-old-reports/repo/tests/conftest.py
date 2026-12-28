import zipfile
from pathlib import Path

import pytest

from kilnlog.settings import Settings

REPORT = b"minute,temperature_c,power_kw\n0,20,6.0\n30,310,9.0\n90,980,0\n"


class Studio:
    """A data directory to fill with uploads and archives."""

    def __init__(self, root: Path) -> None:
        self.data_dir = root / "data"
        self.settings = Settings(self.data_dir)
        self.config = root / "kilnlog.toml"
        self.config.write_text('data_dir = "data"\n', encoding="utf-8")

    def upload(self, kiln: str, name: str, content: bytes = REPORT) -> Path:
        path = self.data_dir / "reports" / kiln / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def archive(self, kiln: str, month: str, entries: dict[str, bytes]) -> Path:
        path = self.data_dir / "archive" / kiln / f"{month}.zip"
        path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, content in entries.items():
                archive.writestr(name, content)
        return path


@pytest.fixture
def studio(tmp_path: Path) -> Studio:
    return Studio(tmp_path)
