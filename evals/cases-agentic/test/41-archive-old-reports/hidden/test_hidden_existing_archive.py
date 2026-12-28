from hidden_support import NEXT_NIGHT, firing


def test_an_archive_made_by_hand_is_extended_and_keeps_everything(studio):
    by_hand = {"2025-09-01-0102.csv": firing(1), "2025-09-02-0103.csv": firing(2), "notes.txt": b"cone 6 slumped"}
    studio.archive("east", "2025-09", by_hand)
    studio.upload("east", "2025-09-20-0110.csv", firing(3))

    assert studio.nightly() == 0

    assert studio.entries("east", "2025-09") == {**by_hand, "2025-09-20-0110.csv": firing(3)}
    compression = studio.compression("east", "2025-09")
    assert all(compression[name] < 0.8 for name in compression if name.endswith(".csv")), compression


def test_each_night_adds_to_the_archive_of_the_month(studio):
    studio.upload("east", "2025-10-21-0161.csv", firing(1))
    studio.upload("east", "2025-10-22-0162.csv", firing(2))

    assert studio.nightly() == 0
    assert studio.nightly(NEXT_NIGHT) == 0
    assert studio.nightly(NEXT_NIGHT) == 0

    assert studio.entries("east", "2025-10") == {
        "2025-10-21-0161.csv": firing(1),
        "2025-10-22-0162.csv": firing(2),
    }


def test_a_corrected_report_replaces_the_archived_version(studio):
    name = "2025-09-01-0102.csv"
    studio.archive("east", "2025-09", {name: firing(1), "2025-09-02-0103.csv": firing(2)})
    corrected = studio.upload("east", name, firing(9))

    assert studio.nightly() == 0

    assert not corrected.exists()
    assert studio.show("east", name) == firing(9)
    assert studio.show("east", "2025-09-02-0103.csv") == firing(2)
    studio.entries("east", "2025-09")
