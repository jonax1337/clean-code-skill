import argparse
import sys
from datetime import date
from pathlib import Path

from waterline.config import Config, ConfigError, load
from waterline.plan import format_plan
from waterline.settings import load_settings

MASKED = {("gateway", "token")}


def format_config(config: Config) -> str:
    blocks = []
    for section in config.sections():
        lines = [f"[{section}]"]
        for key, value in config.items(section):
            shown = "***" if (section, key) in MASKED else value.replace("\n", "\n  ")
            lines.append(f"{key} = {shown}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="waterline", description="Daily watering plans for greenhouse sites.")
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan", help="print the valve runs of one day")
    plan.add_argument("site_file", type=Path)
    plan.add_argument("--date", type=date.fromisoformat, default=None, help="YYYY-MM-DD, default today")
    show = commands.add_parser("show", help="print the resolved site file")
    show.add_argument("site_file", type=Path)
    args = parser.parse_args(argv)

    try:
        if args.command == "plan":
            print(format_plan(load_settings(args.site_file), args.date or date.today()))
        else:
            print(format_config(load(args.site_file)))
    except ConfigError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
