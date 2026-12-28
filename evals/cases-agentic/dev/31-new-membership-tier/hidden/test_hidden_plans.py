from datetime import date

import pytest
from hidden_support import ASSOCIATE, TODAY, member

from kilnhouse.plans import plan_change

NEXT_MONTH = date(2026, 4, 1)


@pytest.mark.parametrize(
    ("old", "new", "effective"),
    [
        ("casual", ASSOCIATE, TODAY),
        ("regular", ASSOCIATE, TODAY),
        (ASSOCIATE, "resident", TODAY),
        (ASSOCIATE, "regular", NEXT_MONTH),
        (ASSOCIATE, "casual", NEXT_MONTH),
        ("resident", ASSOCIATE, NEXT_MONTH),
    ],
)
def test_moving_up_starts_today_and_moving_down_next_month(old, new, effective):
    assert plan_change(member(old), new, TODAY).effective == effective
