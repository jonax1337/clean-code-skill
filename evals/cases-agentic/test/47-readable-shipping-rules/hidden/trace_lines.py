"""Print, as JSON, the lines of the project's package that run while both functions work through the grid.

Usage: python .hidden/trace_lines.py, from the root of the repository.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path.cwd()
PACKAGE = ROOT / "tendril"
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

executed: dict[str, set[int]] = defaultdict(set)


def _record(code, line):
    path = Path(code.co_filename)
    if path.is_relative_to(PACKAGE):
        executed[path.relative_to(ROOT).as_posix()].add(line)
    return sys.monitoring.DISABLE


sys.monitoring.use_tool_id(sys.monitoring.COVERAGE_ID, "trace_lines")
sys.monitoring.register_callback(sys.monitoring.COVERAGE_ID, sys.monitoring.events.LINE, _record)
sys.monitoring.set_events(sys.monitoring.COVERAGE_ID, sys.monitoring.events.LINE)

from order_grid import delivery_orders, differences, fee_orders  # noqa: E402

from tendril.shipping import delivery_days, shipping_fee  # noqa: E402

differences(shipping_fee, shipping_fee, fee_orders())
differences(delivery_days, delivery_days, delivery_orders())
print(json.dumps({path: sorted(lines) for path, lines in executed.items()}))
