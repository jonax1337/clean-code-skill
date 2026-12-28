FORMAT_3 = {
    "version": 3,
    "props": [
        {"name": "Wine glass", "quantity": 24, "place": "Rack B", "tags": ["glass", "fragile"]},
        {"name": "Throne", "quantity": 0, "place": "Scene dock", "tags": ["large"]},
        {"name": "Café sign", "quantity": 5, "place": None, "tags": []},
        {"name": "Letter", "quantity": 0, "place": None, "tags": ["paper"]},
    ],
    "removed": [],
}
UNTOUCHED = [
    "   0  Letter  [no place]",
    "   0  Throne  [Scene dock]",
]


def test_everything_is_there_before_and_after_the_file_is_saved_in_the_new_format(store):
    store.write(FORMAT_3)
    before = [*UNTOUCHED, "   5  Café sign  [no place]", "  24  Wine glass  [Rack B]"]
    assert store.run("list") == before
    assert {"   5  no place", "  24  Rack B"} <= set(store.run("places"))

    store.run("move", "Wine glass", "Rehearsal room", "--quantity", "6", "--from", "Rack B")

    assert store.run("list") == [
        *UNTOUCHED,
        "   5  Café sign  [no place]",
        "   6  Wine glass  [Rehearsal room]",
        "  18  Wine glass  [Rack B]",
    ]
    assert store.run("list", "--tag", "large") == ["   0  Throne  [Scene dock]"]
    assert len(store.run("list", "--tag", "fragile")) == 2


def test_items_without_a_place_can_be_split(store):
    store.write(FORMAT_3)
    store.run("move", "Café sign", "Bar", "--quantity", "1")

    assert store.run("list") == [
        *UNTOUCHED,
        "   1  Café sign  [Bar]",
        "   4  Café sign  [no place]",
        "  24  Wine glass  [Rack B]",
    ]
