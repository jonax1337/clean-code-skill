from datetime import date

from kilnhouse.billing import Charge
from kilnhouse.ledger import export_ledger
from kilnhouse.members import ASSOCIATE, REGULAR, RESIDENT


def test_fees_and_shop_sales_go_to_their_accounts_oldest_first():
    charges = [
        Charge("Ivo Brandt", "clay", 1850, date(2026, 3, 9)),
        Charge("Ivo Brandt", REGULAR, 4200, date(2026, 3, 1)),
        Charge("Zoë Marsh", RESIDENT, 9500, date(2026, 3, 1)),
    ]

    assert export_ledger(charges).splitlines() == [
        "date,account,text,amount",
        "2026-03-01,4020,Ivo Brandt: regular,42.00",
        "2026-03-01,4030,Zoë Marsh: resident,95.00",
        "2026-03-09,4110,Ivo Brandt: clay,18.50",
    ]


def test_associate_fees_have_their_own_account():
    (_, line) = export_ledger([Charge("Lena Voss", ASSOCIATE, 6400, date(2026, 3, 1))]).splitlines()

    assert line == "2026-03-01,4040,Lena Voss: associate,64.00"


def test_odds_and_ends_are_sundry_income():
    (_, line) = export_ledger([Charge("Ana Reis", "apron", 2200, date(2026, 3, 4))]).splitlines()

    assert line == "2026-03-04,4900,Ana Reis: apron,22.00"
