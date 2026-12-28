import json

import pytest

from propstore.errors import UnreadableFile
from propstore.inventory import Inventory
from propstore.models import Holding, Prop, RemovedProp
from propstore.storage import load, save


def test_a_missing_file_is_an_empty_inventory(stock_file):
    inventory = load(stock_file)

    assert inventory.props == []
    assert inventory.removed == []


def test_an_inventory_survives_saving_and_loading(stock_file):
    inventory = Inventory()
    inventory.add("Wine glass", 24, "Rack B", ["glass"])
    inventory.add("Café sign")
    inventory.add("Vase", 2, "Rack A")
    inventory.remove("Vase", "broken")

    save(inventory, stock_file)
    loaded = load(stock_file)

    assert loaded.props == inventory.props
    assert loaded.removed == inventory.removed


def test_saving_leaves_only_the_inventory_file(stock_file):
    save(Inventory(), stock_file)
    save(Inventory(), stock_file)

    assert list(stock_file.parent.iterdir()) == [stock_file]


def test_a_file_from_a_newer_release_is_refused(stock_file):
    stock_file.write_text(json.dumps({"version": 99, "stuff": []}), encoding="utf-8")

    with pytest.raises(UnreadableFile, match="newer propstore"):
        load(stock_file)


def test_a_file_that_is_something_else_is_refused(stock_file):
    stock_file.write_text("name,quantity\n", encoding="utf-8")

    with pytest.raises(UnreadableFile, match="not a propstore file"):
        load(stock_file)


def test_a_split_prop_survives_saving_and_loading(stock_file):
    inventory = Inventory()
    inventory.add("Plate", 5)
    inventory.move("Plate", "Rack B", 2)

    save(inventory, stock_file)

    assert load(stock_file).props == inventory.props


FORMAT_1 = [{"name": "Vase"}, {"name": "Plate", "where": "Rack A", "qty": 6}]
FORMAT_2 = {
    "version": 2,
    "props": [
        {"name": "Vase", "quantity": 1, "place": ""},
        {"name": "Plate", "quantity": 6, "place": "Rack A"},
    ],
}
FORMAT_3 = {
    "version": 3,
    "props": [
        {"name": "Vase", "quantity": 1, "place": None, "tags": []},
        {"name": "Plate", "quantity": 6, "place": "Rack A", "tags": []},
    ],
    "removed": [],
}


@pytest.mark.parametrize("document", [FORMAT_1, FORMAT_2, FORMAT_3])
def test_files_of_every_earlier_format_open(stock_file, document):
    stock_file.write_text(json.dumps(document), encoding="utf-8")

    assert load(stock_file).props == [
        Prop("Vase", [Holding(1, None)]),
        Prop("Plate", [Holding(6, "Rack A")]),
    ]


def test_format_3_keeps_tags_missing_and_removed_props(stock_file):
    throne = {"name": "Throne", "quantity": 0, "place": "Scene dock", "tags": ["large"]}
    vase = {"name": "Vase", "quantity": 2, "place": "Rack A", "tags": ["fragile"]}
    document = {"version": 3, "props": [throne], "removed": [{"prop": vase, "reason": "lent"}]}
    stock_file.write_text(json.dumps(document), encoding="utf-8")

    inventory = load(stock_file)

    assert inventory.props == [Prop("Throne", [Holding(0, "Scene dock")], ["large"])]
    assert inventory.removed == [
        RemovedProp(Prop("Vase", [Holding(2, "Rack A")], ["fragile"]), "lent")
    ]


def test_the_older_file_is_kept_when_it_is_first_saved(stock_file):
    original = json.dumps(FORMAT_3)
    stock_file.write_text(original, encoding="utf-8")

    inventory = load(stock_file)
    assert stock_file.read_text(encoding="utf-8") == original

    save(inventory, stock_file)
    save(inventory, stock_file)

    kept = stock_file.with_name("stock.json.v3.bak")
    assert kept.read_text(encoding="utf-8") == original
