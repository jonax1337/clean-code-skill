import pytest

from propstore.errors import DuplicateProp, InvalidQuantity, UnknownProp
from propstore.inventory import Inventory


def names(inventory: Inventory) -> list[str]:
    return [prop.name for prop in inventory.props]


def test_names_are_unique():
    inventory = Inventory()
    inventory.add("Candlestick")

    with pytest.raises(DuplicateProp):
        inventory.add("Candlestick", 2)


def test_a_negative_quantity_is_rejected():
    with pytest.raises(InvalidQuantity):
        Inventory().add("Candlestick", -1)


def test_moving_an_unknown_prop_is_an_error():
    with pytest.raises(UnknownProp):
        Inventory().move("Candlestick", "Rack B")


def test_a_removed_prop_can_be_restored():
    inventory = Inventory()
    inventory.add("Candlestick")

    inventory.remove("Candlestick", "lent to the school")
    assert names(inventory) == []

    inventory.restore("Candlestick")
    assert names(inventory) == ["Candlestick"]
    assert inventory.removed == []


def test_restoring_does_not_replace_a_prop_with_the_same_name():
    inventory = Inventory()
    inventory.add("Candlestick")
    inventory.remove("Candlestick", "broken")
    inventory.add("Candlestick")

    with pytest.raises(DuplicateProp):
        inventory.restore("Candlestick")


def test_restoring_a_prop_that_was_never_removed_is_an_error():
    with pytest.raises(UnknownProp):
        Inventory().restore("Candlestick")
