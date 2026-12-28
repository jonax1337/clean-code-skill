import zipfile
import zlib
from pathlib import Path

from kilnlog.errors import ArchiveError, ReportNotFound
from kilnlog.files import atomic_writer
from kilnlog.reports import ReportId


class ReportStore:
    """The reports in the data directory, both the uploaded files and the monthly archives."""

    def __init__(self, data_dir: Path) -> None:
        self._reports_dir = data_dir / "reports"
        self._archive_dir = data_dir / "archive"

    def kilns(self) -> list[str]:
        if not self._reports_dir.is_dir():
            return []
        return sorted(path.name for path in self._reports_dir.iterdir() if path.is_dir())

    def report_path(self, kiln: str, report: ReportId) -> Path:
        return self._reports_dir / kiln / report.name

    def archive_path(self, kiln: str, month: str) -> Path:
        return self._archive_dir / kiln / f"{month}.zip"

    def uploaded_reports(self, kiln: str) -> list[ReportId]:
        """The reports in the kiln's upload directory, oldest first."""
        directory = self._reports_dir / kiln
        names = [path.name for path in directory.iterdir()] if directory.is_dir() else []
        return _report_ids(names)

    def unfinished_uploads(self, kiln: str) -> list[Path]:
        return sorted((self._reports_dir / kiln).glob("*.part"))

    def reports_of_month(self, kiln: str, month: str) -> list[ReportId]:
        """All reports of a month, wherever they are, oldest first."""
        uploaded = [report for report in self.uploaded_reports(kiln) if report.month == month]
        return sorted({*uploaded, *self._archived_reports(kiln, month)})

    def read(self, kiln: str, report: ReportId) -> bytes:
        path = self.report_path(kiln, report)
        if path.exists():
            return path.read_bytes()
        archive = self.archive_path(kiln, report.month)
        if archive.exists():
            try:
                with zipfile.ZipFile(archive) as contents:
                    if report.name in contents.namelist():
                        return contents.read(report.name)
            except zipfile.BadZipFile as error:
                raise ArchiveError(f"{archive}: {error}") from error
        raise ReportNotFound(kiln, report.name)

    def add_to_archive(self, kiln: str, month: str, contents: dict[ReportId, bytes]) -> None:
        """Add reports to a month's archive, replacing those it already has; everything else in it is kept.

        The archive is written anew and swapped in at the end, so a failure leaves the existing one untouched.
        """
        path = self.archive_path(kiln, month)
        with atomic_writer(path) as file, zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as archive:
            if path.exists():
                _copy_entries(path, archive, without={report.name for report in contents})
            for report, content in contents.items():
                archive.writestr(report.name, content)

    def _archived_reports(self, kiln: str, month: str) -> list[ReportId]:
        archive = self.archive_path(kiln, month)
        if not archive.exists():
            return []
        try:
            with zipfile.ZipFile(archive) as contents:
                return _report_ids(contents.namelist())
        except zipfile.BadZipFile as error:
            raise ArchiveError(f"{archive}: {error}") from error


def _copy_entries(source: Path, target: zipfile.ZipFile, without: set[str]) -> None:
    try:
        with zipfile.ZipFile(source) as existing:
            target.comment = existing.comment
            for entry in existing.infolist():
                if entry.filename not in without:
                    target.writestr(entry, existing.read(entry))
    except (zipfile.BadZipFile, zlib.error, EOFError, RuntimeError) as error:
        raise ArchiveError(f"{source}: {error}") from error


def _report_ids(names: list[str]) -> list[ReportId]:
    return sorted(report for name in names if (report := ReportId.from_name(name)) is not None)
