import pytest
from hidden_support import NEXT_NIGHT, Studio, fill_disk_after, firing

ARCHIVED = {"2025-09-01-0102.csv": firing(1), "2025-09-02-0103.csv": firing(2)}
UPLOADED = {"2025-09-20-0110.csv": firing(3), "2025-09-21-0111.csv": firing(4), "2025-09-22-0112.csv": firing(5)}
EVERYTHING = {**ARCHIVED, **UPLOADED}


def fill(studio: Studio) -> None:
    studio.archive("east", "2025-09", ARCHIVED)
    for name, content in UPLOADED.items():
        studio.upload("east", name, content)


def bytes_needed(studio: Studio) -> int:
    fill(studio)
    with pytest.MonkeyPatch.context() as patch:
        written = fill_disk_after(patch, float("inf"))
        assert studio.nightly() == 0
    return sum(written)


@pytest.mark.parametrize("share", [0, 0.2, 0.4, 0.6, 0.8, 0.95, 0.9999])
def test_a_full_disk_costs_no_report_and_the_next_night_finishes(studio, tmp_path, share):
    needed = bytes_needed(Studio(tmp_path / "rehearsal"))
    fill(studio)

    with pytest.MonkeyPatch.context() as patch:
        fill_disk_after(patch, int(needed * share))
        status = studio.nightly()

    assert status == 1
    for name, content in EVERYTHING.items():
        assert studio.show("east", name) == content

    assert studio.nightly(NEXT_NIGHT) == 0
    assert studio.entries("east", "2025-09") == EVERYTHING
    leftovers = {name for name, content in studio.files().items() if content}
    assert leftovers == {"archive/east/2025-09.zip"}
