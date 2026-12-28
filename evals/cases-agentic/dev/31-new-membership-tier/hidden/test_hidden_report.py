from hidden_support import ASSOCIATE, member

from kilnhouse.report import membership_report


def rows(members) -> list[list[str]]:
    return [line.split() for line in membership_report(members).splitlines()[1:]]


def test_associates_are_listed_between_residents_and_regulars_and_count_in_the_total():
    members = [
        member("casual"),
        member("regular"),
        member(ASSOCIATE, "Ivo Brandt"),
        member(ASSOCIATE, "Lena Voss"),
        member(ASSOCIATE, "Tom Ashby", active=False),
        member("resident"),
    ]

    assert rows(members) == [
        ["resident", "1", "95.00"],
        ["associate", "2", "128.00"],
        ["regular", "1", "42.00"],
        ["casual", "1", "15.00"],
        ["total", "5", "280.00"],
    ]
