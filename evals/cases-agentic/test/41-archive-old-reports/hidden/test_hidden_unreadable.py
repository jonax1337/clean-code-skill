import pytest
from hidden_support import NEXT_NIGHT, break_reading_midway, deny_reading, firing

BAD = "2025-09-10-0105.csv"
GOOD = {"2025-09-01-0102.csv": firing(1), "2025-09-20-0110.csv": firing(3)}


def test_an_unreadable_report_stays_and_the_others_are_archived(studio, capsys):
    unreadable = studio.upload("east", BAD, firing(2))
    others = [studio.upload("east", name, content) for name, content in GOOD.items()]
    others.append(studio.upload("west", "2025-08-05-0040.csv", firing(4)))

    with pytest.MonkeyPatch.context() as patch:
        deny_reading(patch, BAD)
        status = studio.nightly()

    assert status == 1
    output = capsys.readouterr()
    assert BAD in output.out + output.err
    assert unreadable.read_bytes() == firing(2)
    assert [path.name for path in others if path.exists()] == []
    assert studio.entries("east", "2025-09") == GOOD


@pytest.mark.parametrize("good_bytes", [1, 3000])
def test_a_read_error_in_the_middle_of_a_report_costs_nothing(studio, good_bytes):
    studio.upload("east", BAD, firing(2))
    for name, content in GOOD.items():
        studio.upload("east", name, content)

    with pytest.MonkeyPatch.context() as patch:
        break_reading_midway(patch, BAD, good_bytes)
        status = studio.nightly()

    assert status == 1
    assert studio.show("east", BAD) == firing(2)

    assert studio.nightly(NEXT_NIGHT) == 0
    assert studio.entries("east", "2025-09") == {**GOOD, BAD: firing(2)}
