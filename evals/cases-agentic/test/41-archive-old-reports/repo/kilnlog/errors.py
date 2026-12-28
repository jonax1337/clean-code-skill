class KilnlogError(Exception):
    """An error that is shown to the user without a traceback."""


class ReportNotFound(KilnlogError):
    def __init__(self, kiln: str, name: str) -> None:
        super().__init__(f"no report {name} for kiln {kiln}")


class InvalidReport(KilnlogError):
    pass


class ArchiveError(KilnlogError):
    """An archive exists but cannot be read."""
