import json

import pytest

from propstore.errors import UnreadableFile
from propstore.inventory import Inventory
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
