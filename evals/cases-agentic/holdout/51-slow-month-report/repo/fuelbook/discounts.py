from collections.abc import Iterable
from datetime import date
from decimal import Decimal

from fuelbook.models import DiscountRule

ANY = "*"
NO_DISCOUNT = Decimal(0)


class DiscountTable:
    def __init__(self, rules: Iterable[DiscountRule]) -> None:
        self._rules = list(rules)

    def percent_for(self, site: str, product: str, day: date) -> Decimal:
        for rule in self._rules:
            if _applies(rule, site, product, day):
                return rule.percent
        return NO_DISCOUNT


def _applies(rule: DiscountRule, site: str, product: str, day: date) -> bool:
    return (
        rule.site in (site, ANY)
        and rule.product in (product, ANY)
        and rule.first_day <= day
        and (rule.last_day is None or day <= rule.last_day)
    )
