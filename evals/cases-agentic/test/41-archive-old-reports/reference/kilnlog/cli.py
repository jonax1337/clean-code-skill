import argparse
import sys
from datetime import date
from pathlib import Path

from kilnlog.billing import monthly_energy
from kilnlog.errors import KilnlogError, ReportNotFound
from kilnlog.housekeeping import run_housekeeping
from kilnlog.reports import ReportId
from kilnlog.settings import Settings, load_settings
from kilnlog.store import ReportStore


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        return args.command(load_settings(args.config), args)
    except KilnlogError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kilnlog", description="Firing reports of the studio's kilns.")
    parser.add_argument("--config", type=Path, default=Path("kilnlog.toml"), help="settings file")
    commands = parser.add_subparsers(required=True)

    show = commands.add_parser("show", help="print a firing report")
    show.add_argument("kiln")
    show.add_argument("report", help="file name of the report")
    show.set_defaults(command=_show)

    energy = commands.add_parser("energy", help="energy used by a kiln in a month")
    energy.add_argument("kiln")
    energy.add_argument("month", help="YYYY-MM")
    energy.set_defaults(command=_energy)

    nightly = commands.add_parser("nightly", help="clean up the data directory")
    nightly.add_argument("--dry-run", action="store_true", help="print what would be done, change nothing")
    nightly.add_argument("--date", type=date.fromisoformat, default=None, help="run as if it were this day")
    nightly.set_defaults(command=_nightly)
    return parser


def _show(settings: Settings, args: argparse.Namespace) -> int:
    report = ReportId.from_name(args.report)
    if report is None:
        raise ReportNotFound(args.kiln, args.report)
    print(ReportStore(settings.data_dir).read(args.kiln, report).decode("utf-8"), end="")
    return 0


def _energy(settings: Settings, args: argparse.Namespace) -> int:
    usage = monthly_energy(ReportStore(settings.data_dir), args.kiln, args.month)
    for name, kwh in usage.items():
        print(f"{name}  {kwh:8.1f} kWh")
    print(f"total  {sum(usage.values()):.1f} kWh")
    return 0


def _nightly(settings: Settings, args: argparse.Namespace) -> int:
    result = run_housekeeping(settings, args.date or date.today(), args.dry_run)
    prefix = "would have " if args.dry_run else ""
    for upload in result.removed_uploads:
        print(f"{prefix}removed unfinished upload {upload}")
    for report in result.archived_reports:
        print(f"{prefix}archived {report}")
    if result.removed_log_lines:
        print(f"{prefix}removed {result.removed_log_lines} old log lines")
    for problem in result.problems:
        print(f"problem: {problem}", file=sys.stderr)
    return 1 if result.problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
