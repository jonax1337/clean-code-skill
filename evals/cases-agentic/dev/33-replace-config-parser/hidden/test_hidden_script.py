import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_check_sites_reads_every_site_without_tokens():
    env = {name: value for name, value in os.environ.items() if not name.endswith("_TOKEN")}
    completed = subprocess.run(
        [sys.executable, "scripts/check_sites.py"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60
    )

    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert completed.stdout.splitlines() == [
        "ok glasshouse.ini: 3 zones, 2 start times",
        "ok orchard.ini: 2 zones, 2 start times",
    ]
