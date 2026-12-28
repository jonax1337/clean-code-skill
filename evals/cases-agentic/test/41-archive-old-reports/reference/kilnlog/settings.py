import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    stale_upload_days: int = 2
    archive_after_days: int = 90
    log_lines_kept: int = 5000


def load_settings(path: Path) -> Settings:
    """Read the settings file; a relative `data_dir` is relative to the file."""
    values = tomllib.loads(path.read_text(encoding="utf-8"))
    return Settings(path.parent / values["data_dir"], **values.get("housekeeping", {}))
