"""Read every site file and report the ones that would not load: python scripts/check_sites.py"""

import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from waterline.config import Config, ConfigError, IniParser  # noqa: E402
from waterline.settings import settings_from  # noqa: E402

SHARED = {"common.ini"}


def main() -> int:
    parser = IniParser(env=defaultdict(lambda: "unset"))
    status = 0
    for path in sorted((ROOT / "sites").glob("*.ini")):
        if path.name in SHARED:
            continue
        try:
            settings = settings_from(Config(path, parser.read(path)))
        except ConfigError as error:
            print(f"FAILED {error}")
            status = 1
        else:
            print(f"ok {path.name}: {len(settings.zones)} zones, {len(settings.schedule)} start times")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
