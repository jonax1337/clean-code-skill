import zipfile

from hidden_support import firing


def test_a_damaged_archive_is_kept_and_reported_and_the_rest_is_archived(studio):
    archive = studio.archive("east", "2025-09", {"2025-09-01-0102.csv": firing(1)})
    damaged = archive.read_bytes()[:-40]
    archive.write_bytes(damaged)
    studio.upload("east", "2025-09-10-0105.csv", firing(2))
    others = [
        studio.upload("east", "2025-10-01-0120.csv", firing(3)),
        studio.upload("west", "2025-09-10-0050.csv", firing(4)),
    ]

    assert studio.nightly() == 1

    assert damaged in studio.files().values(), "the damaged archive, which may be repairable, is gone"
    assert studio.show("east", "2025-09-10-0105.csv") == firing(2)
    assert [path.name for path in others if path.exists()] == []
    assert studio.show("east", "2025-10-01-0120.csv") == firing(3)
    assert studio.show("west", "2025-09-10-0050.csv") == firing(4)


def test_a_damaged_entry_is_not_dropped_from_the_archive(studio):
    archive = studio.archive("east", "2025-09", {"2025-09-01-0102.csv": firing(1)})
    with zipfile.ZipFile(archive, "a") as contents:
        contents.writestr("notes.txt", b"cone 6 slumped")
    damaged_note = b"cone 6 slXmped"
    archive.write_bytes(archive.read_bytes().replace(b"cone 6 slumped", damaged_note))
    studio.upload("east", "2025-09-10-0105.csv", firing(2))
    other = studio.upload("east", "2025-10-01-0120.csv", firing(3))

    studio.nightly()  # whether this is a problem depends on whether the step has to read the old entries

    assert any(damaged_note in content for content in studio.files().values())
    assert studio.show("east", "2025-09-01-0102.csv") == firing(1)
    assert studio.show("east", "2025-09-10-0105.csv") == firing(2)
    assert not other.exists()
    assert studio.show("east", "2025-10-01-0120.csv") == firing(3)
