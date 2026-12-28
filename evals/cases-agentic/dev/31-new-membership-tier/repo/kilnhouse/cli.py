import argparse
from datetime import date
from pathlib import Path

from kilnhouse.billing import membership_charges
from kilnhouse.ledger import export_ledger
from kilnhouse.members import load_members, save_members
from kilnhouse.report import membership_report
from kilnhouse.sheet import read_sheet


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "import":
        members = read_sheet(args.sheet.read_text(encoding="utf-8-sig"))
        save_members(args.members, members)
        print(f"imported {len(members)} members")
    elif args.command == "report":
        print(membership_report(load_members(args.members)), end="")
    else:
        print(export_ledger(membership_charges(load_members(args.members), args.month)), end="")
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kilnhouse", description="Back office of the pottery studio.")
    commands = parser.add_subparsers(dest="command", required=True)

    import_command = commands.add_parser("import", help="turn the front desk's CSV into a member file")
    import_command.add_argument("sheet", type=Path)
    import_command.add_argument("members", type=Path)

    report = commands.add_parser("report", help="print members and income per membership")
    report.add_argument("members", type=Path)

    ledger = commands.add_parser("ledger", help="print the month's fees as CSV for the bookkeeper")
    ledger.add_argument("members", type=Path)
    ledger.add_argument("month", type=_month, help="YYYY-MM")
    return parser


def _month(text: str) -> date:
    return date.fromisoformat(f"{text}-01")


if __name__ == "__main__":
    raise SystemExit(main())
