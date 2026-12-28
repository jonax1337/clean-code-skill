import argparse
import sys
from pathlib import Path

from propstore import report, storage
from propstore.errors import PropstoreError
from propstore.inventory import Inventory

DEFAULT_FILE = Path("propstore.json")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="propstore", description="Keep track of a group's props.")
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE, help="the inventory file")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="add a prop")
    add.add_argument("name")
    add.add_argument("--quantity", type=int, default=1)
    add.add_argument("--place")
    add.add_argument("--tag", action="append", default=[], dest="tags")
    add.set_defaults(
        change=lambda inventory, args: inventory.add(args.name, args.quantity, args.place, args.tags)
    )

    move = commands.add_parser("move", help="put a prop in another place")
    move.add_argument("name")
    move.add_argument("place")
    move.add_argument("--quantity", type=int, help="move only this many (default: all)")
    move.add_argument("--from", dest="origin", metavar="PLACE", help="the place to take them from")
    move.set_defaults(
        change=lambda inventory, args: inventory.move(
            args.name, args.place, args.quantity, args.origin
        )
    )

    remove = commands.add_parser("remove", help="take a prop out of the inventory")
    remove.add_argument("name")
    remove.add_argument("--reason", required=True)
    remove.set_defaults(change=lambda inventory, args: inventory.remove(args.name, args.reason))

    restore = commands.add_parser("restore", help="bring a removed prop back")
    restore.add_argument("name")
    restore.set_defaults(change=lambda inventory, args: inventory.restore(args.name))

    listing = commands.add_parser("list", help="list the props")
    listing.add_argument("--place")
    listing.add_argument("--tag")
    listing.set_defaults(show=lambda inventory, args: report.list_lines(inventory, args.place, args.tag))

    places = commands.add_parser("places", help="list the places")
    places.set_defaults(show=lambda inventory, args: report.place_lines(inventory))

    removed = commands.add_parser("removed", help="list the removed props")
    removed.set_defaults(show=lambda inventory, args: report.removed_lines(inventory))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        inventory = storage.load(args.file)
        if "change" in args:
            args.change(inventory, args)
            storage.save(inventory, args.file)
        else:
            _print_lines(args.show(inventory, args))
    except PropstoreError as error:
        print(f"propstore: {error}", file=sys.stderr)
        return 1
    return 0


def _print_lines(lines: list[str]) -> None:
    for line in lines:
        print(line)


def run() -> None:
    raise SystemExit(main())
