import argparse
import sys
from pathlib import Path

from tendril.catalog import load_catalog, load_orders
from tendril.errors import TendrilError
from tendril.quote import build_quote, format_quote


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print quotes for a file of orders.")
    parser.add_argument("orders", type=Path, help="JSON file with the orders")
    parser.add_argument("--catalog", type=Path, required=True, help="JSON file with the products")
    parser.add_argument("--service", default="standard", help="standard (default) or express")
    args = parser.parse_args(argv)

    failed = False
    for order in load_orders(args.orders, load_catalog(args.catalog)):
        try:
            print(format_quote(build_quote(order, args.service)))
        except TendrilError as error:
            print(f"Order {order.reference}: {error}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
