import argparse
from pathlib import Path

from fuelbook.loader import load_customer
from fuelbook.models import Month
from fuelbook.render import render
from fuelbook.report import build_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print the monthly fuel card report of a customer.")
    parser.add_argument("folder", type=Path, help="customer folder with the CSV files")
    parser.add_argument("month", type=Month.parse, help="month to report, as YYYY-MM")
    args = parser.parse_args(argv)

    print(render(build_report(load_customer(args.folder), args.month)), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
