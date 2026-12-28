"""Print, as JSON, which broken shipping rules the project's own tests notice.

Usage: python .hidden/broken_rules.py, from the root of the repository.
The tests run against the original `shipping_fee` and `delivery_days`, put in place of the current ones, so tests of
new helpers and properties still find them. Then they run once per rule with the results of that rule changed.
"""

import contextlib
import importlib
import io
import json
import pkgutil
import sys
from pathlib import Path

import pytest

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

import original_shipping  # noqa: E402

import tendril  # noqa: E402
from tendril import shipping  # noqa: E402
from tendril.zones import zone_for  # noqa: E402


def _has_bulky(order):
    return any(line.product.bulky for line in order.lines)


def _has_lead_time(order):
    return any(line.product.lead_days for line in order.lines)


def _goods(order):
    return order.subtotal_cents - order.discount_cents


# For which orders each rule decides the result. None of them is covered by the tests of the original repository.
FEE_RULES = {
    "island fee": lambda order, service, zone: zone == "islands",
    "standard fee abroad": lambda order, service, zone: service == "standard" and zone == "abroad",
    "standard fee above 2 kg": lambda order, service, zone: service == "standard" and order.weight_g > 2000,
    "free shipping for members": lambda order, service, zone: (
        service == "standard" and zone != "abroad" and order.customer.member and 4000 <= _goods(order) < 7500
    ),
    "express fee from 2 kg": lambda order, service, zone: service == "express" and order.weight_g >= 2000,
    "member discount on express": lambda order, service, zone: service == "express" and order.customer.member,
    "bulky surcharge": lambda order, service, zone: _has_bulky(order),
}
DELIVERY_RULES = {
    "standard delivery outside home": lambda order, service, zone: service == "standard" and zone != "home",
    "express delivery": lambda order, service, zone: service == "express",
    "slower when bulky or heavy": lambda order, service, zone: _has_bulky(order) or order.weight_g > 20_000,
    "lead time": lambda order, service, zone: _has_lead_time(order),
    "faster for members": lambda order, service, zone: service == "standard" and order.customer.member,
}

broken_rule = None


def shipping_fee(order, service="standard"):
    fee = original_shipping.shipping_fee(order, service)
    return fee + 1 if _is_broken(FEE_RULES, order, service) else fee


def delivery_days(order, service="standard"):
    earliest, latest = original_shipping.delivery_days(order, service)
    return (earliest, latest + 1) if _is_broken(DELIVERY_RULES, order, service) else (earliest, latest)


def _is_broken(rules, order, service):
    return broken_rule in rules and rules[broken_rule](order, service, zone_for(order.address))


def _replace_everywhere(replacements):
    modules = [
        importlib.import_module(module.name)
        for module in pkgutil.walk_packages(tendril.__path__, "tendril.")
        if not module.name.endswith("__main__")
    ]
    for current, replacement in replacements:
        for module in modules:
            for name, value in list(vars(module).items()):
                if value is current:
                    setattr(module, name, replacement)


def _run_tests():
    output = io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        exit_code = pytest.main(["-q", "-p", "no:cacheprovider"])
    return exit_code, output.getvalue()


_replace_everywhere([(shipping.shipping_fee, shipping_fee), (shipping.delivery_days, delivery_days)])
exit_code, output = _run_tests()
noticed = {}
if exit_code == pytest.ExitCode.OK:
    for broken_rule in [*FEE_RULES, *DELIVERY_RULES]:
        noticed[broken_rule] = _run_tests()[0] == pytest.ExitCode.TESTS_FAILED
print(
    json.dumps(
        {
            "passes_on_original": exit_code == pytest.ExitCode.OK,
            "output": output[-1500:],
            "fee_rules": {rule: noticed.get(rule, False) for rule in FEE_RULES},
            "delivery_rules": {rule: noticed.get(rule, False) for rule in DELIVERY_RULES},
        }
    )
)
