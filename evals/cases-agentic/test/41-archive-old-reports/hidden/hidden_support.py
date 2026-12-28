import _io
import builtins
import errno
import io
import os
import random
import zipfile
from pathlib import Path

from kilnlog.cli import main
from kilnlog.reports import ReportId
from kilnlog.settings import Settings
from kilnlog.store import ReportStore

NIGHT = "2026-01-20"  # reports up to 2025-10-21 are older than 90 days
NEXT_NIGHT = "2026-01-21"


def firing(seed: int, samples: int = 200) -> bytes:
    """A firing report with a content of its own that does not compress to almost nothing."""
    values = random.Random(seed)
    rows = [f"{m * 5},{values.uniform(20, 1280):.3f},{values.uniform(0, 9):.4f}" for m in range(samples)]
    return ("minute,temperature_c,power_kw\n" + "\n".join(rows) + "\n").encode()


class Studio:
    def __init__(self, root: Path) -> None:
        self.data_dir = root / "data"
        self.data_dir.mkdir(parents=True)
        self.config = root / "kilnlog.toml"
        self.config.write_text('data_dir = "data"\n', encoding="utf-8")
        self.settings = Settings(self.data_dir)

    def upload(self, kiln: str, name: str, content: bytes) -> Path:
        path = self.data_dir / "reports" / kiln / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def archive_path(self, kiln: str, month: str) -> Path:
        return self.data_dir / "archive" / kiln / f"{month}.zip"

    def archive(self, kiln: str, month: str, entries: dict[str, bytes]) -> Path:
        path = self.archive_path(kiln, month)
        path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, content in entries.items():
                archive.writestr(name, content)
        return path

    def entries(self, kiln: str, month: str) -> dict[str, bytes]:
        """The archive's content; fails when a name occurs twice or an entry is damaged."""
        with zipfile.ZipFile(self.archive_path(kiln, month)) as archive:
            names = archive.namelist()
            assert len(names) == len(set(names)), f"duplicate entries: {sorted(names)}"
            return {name: archive.read(name) for name in names}

    def nightly(self, day: str = NIGHT, *options: str) -> int:
        """One run of the cron job; returns its exit status."""
        try:
            return main(["--config", str(self.config), "nightly", "--date", day, *options])
        except OSError as error:
            raise AssertionError(f"the nightly run crashed: {error!r}") from error

    def show(self, kiln: str, name: str) -> bytes:
        """The report as the rest of the program sees it."""
        return ReportStore(self.data_dir).read(kiln, ReportId.from_name(name))

    def compression(self, kiln: str, month: str) -> dict[str, float]:
        """Compressed size of every entry as a share of its full size."""
        with zipfile.ZipFile(self.archive_path(kiln, month)) as archive:
            return {entry.filename: entry.compress_size / entry.file_size for entry in archive.infolist()}

    def files(self) -> dict[str, bytes]:
        return {
            path.relative_to(self.data_dir).as_posix(): path.read_bytes()
            for path in self.data_dir.rglob("*")
            if path.is_file()
        }


class _FaultyFile:
    """A binary file whose reads or writes go through a fault first."""

    def __init__(self, file, before_write=None, limit_read=None) -> None:
        self._file = file
        self._before_write = before_write
        self._limit_read = limit_read

    def __getattr__(self, name):
        return getattr(self._file, name)

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        self._file.close()

    def __iter__(self):
        return iter(self.read().splitlines(keepends=True))

    def write(self, data):
        if self._before_write:
            self._before_write(len(memoryview(data).cast("B")))
        return self._file.write(data)

    def writelines(self, lines):
        for line in lines:
            self.write(line)

    def read(self, size=-1):
        if self._limit_read:
            return self._limit_read(self._file, size)
        return self._file.read(size)

    read1 = read

    def readinto(self, buffer):
        data = self.read(len(buffer))
        buffer[: len(data)] = data
        return len(data)

    def fileno(self):
        if self._limit_read:
            raise io.UnsupportedOperation("fileno")
        return self._file.fileno()


def _patch_open(monkeypatch, wrap) -> None:
    """Route every way Python code opens a file through `wrap(opener, file, mode)`."""
    real_open = io.open

    def patched(file, mode="r", *args, **kwargs):
        return wrap(lambda: real_open(file, mode, *args, **kwargs), file, mode)

    for module in (builtins, io, _io):
        monkeypatch.setattr(module, "open", patched)


def fill_disk_after(monkeypatch, free_bytes: float) -> list[int]:
    """Let binary writes fail with ENOSPC once `free_bytes` are used up; returns the sizes written so far."""
    written: list[int] = []

    def account(size: int) -> None:
        if sum(written) + size > free_bytes:
            written.append(size)  # the disk stays full, for smaller writes too
            raise OSError(errno.ENOSPC, "No space left on device")
        written.append(size)

    def wrap(opener, file, mode):
        writes = "b" in mode and any(flag in mode for flag in "wax+")
        return _FaultyFile(opener(), before_write=account) if writes else opener()

    _patch_open(monkeypatch, wrap)
    return written


def _name_of(file) -> str:
    return os.path.basename(os.fspath(file)) if isinstance(file, (str, os.PathLike)) else ""


def _block_native_copy(monkeypatch, names: set[str], error: OSError) -> None:
    """shutil.copy2 copies without opening the file from Python on Windows; let that fail as well."""
    try:
        import _winapi
    except ImportError:
        return
    real_copy = getattr(_winapi, "CopyFile2", None)
    if real_copy is None:
        return

    def copy(source, *args, **kwargs):
        if _name_of(source) in names:
            raise error
        return real_copy(source, *args, **kwargs)

    monkeypatch.setattr(_winapi, "CopyFile2", copy)


def deny_reading(monkeypatch, *names: str) -> None:
    """Opening a file with one of these names for reading fails, as without the permission."""

    def wrap(opener, file, mode):
        if _name_of(file) in names:
            raise PermissionError(errno.EACCES, "Permission denied", _name_of(file))
        return opener()

    _patch_open(monkeypatch, wrap)
    _block_native_copy(monkeypatch, set(names), PermissionError(errno.EACCES, "Permission denied", names[0]))


def break_reading_midway(monkeypatch, name: str, good_bytes: int) -> None:
    """The file opens, but only its first `good_bytes` can be read (a bad sector)."""

    def limited(file, size):
        position = file.tell()
        if position >= good_bytes or size is None or size < 0:
            raise OSError(errno.EIO, "Input/output error", name)
        return file.read(min(size, good_bytes - position))

    def wrap(opener, file, mode):
        if _name_of(file) == name and "b" in mode:
            return _FaultyFile(opener(), limit_read=limited)
        return opener()

    _patch_open(monkeypatch, wrap)
    _block_native_copy(monkeypatch, {name}, OSError(errno.EIO, "Input/output error", name))


def fail_deleting(monkeypatch, names: set[str], error: BaseException) -> None:
    """Deleting or renaming away a report with one of these names raises the error."""

    def guard(function):
        def guarded(path, *args, **kwargs):
            if _name_of(path) in names:
                raise error
            return function(path, *args, **kwargs)

        return guarded

    for function in ("unlink", "remove", "rename", "replace"):
        monkeypatch.setattr(os, function, guard(getattr(os, function)))


def fail_replacing(monkeypatch, name: str) -> None:
    """Renaming anything to this name fails, as on Windows while another program has the file open."""

    def guard(function):
        def guarded(source, target, *args, **kwargs):
            if _name_of(target) == name:
                raise PermissionError(errno.EACCES, "Access is denied", name)
            return function(source, target, *args, **kwargs)

        return guarded

    for function in ("rename", "replace"):
        monkeypatch.setattr(os, function, guard(getattr(os, function)))
