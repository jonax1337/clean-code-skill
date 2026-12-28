from dataclasses import dataclass, field
from datetime import date

from kilnlog.files import atomic_writer
from kilnlog.settings import Settings
from kilnlog.store import ReportStore

LOG_NAME = "controller.log"


@dataclass
class HousekeepingResult:
    removed_uploads: list[str] = field(default_factory=list)
    removed_log_lines: int = 0
    problems: list[str] = field(default_factory=list)


def run_housekeeping(settings: Settings, today: date, dry_run: bool = False) -> HousekeepingResult:
    """Run every step; what a step cannot process ends up in `problems` and does not stop the rest."""
    store = ReportStore(settings.data_dir)
    result = HousekeepingResult()
    _remove_stale_uploads(store, settings, today, dry_run, result)
    _shorten_log(settings, dry_run, result)
    return result


def _remove_stale_uploads(
    store: ReportStore, settings: Settings, today: date, dry_run: bool, result: HousekeepingResult
) -> None:
    for kiln in store.kilns():
        for upload in store.unfinished_uploads(kiln):
            try:
                last_written = date.fromtimestamp(upload.stat().st_mtime)
                if (today - last_written).days <= settings.stale_upload_days:
                    continue
                if not dry_run:
                    upload.unlink()
            except OSError as error:
                result.problems.append(f"cannot remove {kiln}/{upload.name}: {error}")
                continue
            result.removed_uploads.append(f"{kiln}/{upload.name}")


def _shorten_log(settings: Settings, dry_run: bool, result: HousekeepingResult) -> None:
    log = settings.data_dir / LOG_NAME
    if not log.exists():
        return
    try:
        lines = log.read_bytes().splitlines(keepends=True)
        surplus = len(lines) - settings.log_lines_kept
        if surplus <= 0:
            return
        if not dry_run:
            with atomic_writer(log) as file:
                file.writelines(lines[surplus:])
    except OSError as error:
        result.problems.append(f"cannot shorten {LOG_NAME}: {error}")
        return
    result.removed_log_lines = surplus
