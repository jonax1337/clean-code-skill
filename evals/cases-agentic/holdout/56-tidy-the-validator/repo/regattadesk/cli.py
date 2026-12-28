import argparse
import json
import sys
from pathlib import Path

from regattadesk.config import load_regatta
from regattadesk.intake import take_in
from regattadesk.letters import render_letter
from regattadesk.report import render_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="regattadesk", description="Check regatta entries.")
    parser.add_argument("regatta", type=Path, help="the notice of race as JSON")
    parser.add_argument("entries", type=Path, help="the entries exported from the form")
    parser.add_argument("--letters", action="store_true", help="write the answers to the skippers instead")
    args = parser.parse_args(argv)

    regatta = load_regatta(args.regatta)
    intake = take_in(json.loads(args.entries.read_text(encoding="utf-8")), regatta)
    if args.letters:
        print("\n---\n\n".join(render_letter(item, regatta) for item in intake.checked), end="")
    else:
        print(render_report(intake, regatta), end="")
    return 0 if all(item.accepted for item in intake.checked) else 1


if __name__ == "__main__":
    sys.exit(main())
