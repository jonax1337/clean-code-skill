import pytest

FORMAT_1 = [
    {"name": "Wine glass", "where": "Rack B", "qty": 24},
    {"name": "Sword", "where": "Armoury"},
    {"name": "Plate", "qty": 5},
    {"name": "Vase"},
    {"name": "Throne", "where": "Scene dock", "qty": 0},
]
FORMAT_2 = {
    "version": 2,
    "props": [
        {"name": "Wine glass", "quantity": 24, "place": "Rack B"},
        {"name": "Sword", "quantity": 1, "place": "Armoury"},
        {"name": "Plate", "quantity": 5, "place": ""},
        {"name": "Vase", "quantity": 1, "place": ""},
        {"name": "Throne", "quantity": 0, "place": "Scene dock"},
    ],
}
REST = [
    "   0  Throne  [Scene dock]",
    "   1  Sword  [Armoury]",
    "   1  Vase  [no place]",
]


@pytest.mark.parametrize("document", [FORMAT_1, FORMAT_2], ids=["format 1", "format 2"])
def test_old_files_open_with_everything_and_work_with_split_props(store, document):
    original = store.write(document)
    assert store.run("list") == [*REST, "   5  Plate  [no place]", "  24  Wine glass  [Rack B]"]
    assert store.run("removed") == []
    assert store.path.read_bytes() == original

    store.run("move", "Wine glass", "Rehearsal room", "--quantity", "6", "--from", "Rack B")
    store.run("move", "Plate", "Rack A", "--quantity", "2")

    assert store.run("list") == [
        *REST,
        "   2  Plate  [Rack A]",
        "   3  Plate  [no place]",
        "   6  Wine glass  [Rehearsal room]",
        "  18  Wine glass  [Rack B]",
    ]
