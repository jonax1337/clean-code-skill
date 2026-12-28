from collections import defaultdict
from collections.abc import Iterable
from datetime import date
from decimal import Decimal
from itertools import product as combinations

from fuelbook.models import DiscountRule

ANY = "*"
NO_DISCOUNT = Decimal(0)


class DiscountTable:
    def __init__(self, rules: Iterable[DiscountRule]) -> None:
        # Each rule keeps its position in the list, because the first rule that applies counts.
        self._rules: defaultdict[tuple[str, str], list[tuple[int, DiscountRule]]] = defaultdict(list)
        for position, rule in enumerate(rules):
            self._rules[rule.site, rule.product].append((position, rule))

    def percent_for(self, site: str, product: str, day: date) -> Decimal:
        first_position, percent = None, NO_DISCOUNT
        for key in combinations((site, ANY), (product, ANY)):
            for position, rule in self._rules.get(key, []):
                if first_position is not None and position > first_position:
                    break
                if _is_valid_on(rule, day):
                    first_position, percent = position, rule.percent
                    break
        return percent


def _is_valid_on(rule: DiscountRule, day: date) -> bool:
    return rule.first_day <= day and (rule.last_day is None or day <= rule.last_day)
