import pytest

from propstore.errors import DuplicateProp, InvalidQuantity, UnknownOrigin, UnknownProp
from propstore.inventory import Inventory
from propstore.models import NO_PLACE, Holding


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


def test_moving_more_than_there_is_changes_nothing():
    inventory = Inventory()
    inventory.add("Wine glass", 24, "Rack B")

    with pytest.raises(InvalidQuantity):
        inventory.move("Wine glass", "Rehearsal room", 25)

    assert inventory.find("Wine glass").holdings == [Holding(24, "Rack B")]


@pytest.mark.parametrize("quantity", [0, -1])
def test_moving_less_than_one_is_rejected(quantity):
    inventory = Inventory()
    inventory.add("Wine glass", 24, "Rack B")

    with pytest.raises(InvalidQuantity):
        inventory.move("Wine glass", "Rehearsal room", quantity)


def test_a_quantity_of_a_split_prop_needs_an_origin():
    inventory = Inventory()
    inventory.add("Wine glass", 24, "Rack B")
    inventory.move("Wine glass", "Rehearsal room", 6)

    with pytest.raises(UnknownOrigin, match="--from"):
        inventory.move("Wine glass", "Bar", 2)


def test_moving_from_a_place_the_prop_is_not_in_is_an_error():
    inventory = Inventory()
    inventory.add("Wine glass", 24, "Rack B")

    with pytest.raises(UnknownOrigin, match="Rack A"):
        inventory.move("Wine glass", "Bar", 2, "Rack A")


def test_items_without_a_place_can_be_moved_by_their_label():
    inventory = Inventory()
    inventory.add("Plate", 5)
    inventory.move("Plate", "Rack B", 2)

    inventory.move("Plate", "Rack A", origin=NO_PLACE)

    assert inventory.find("Plate").holdings == [Holding(2, "Rack B"), Holding(3, "Rack A")]
