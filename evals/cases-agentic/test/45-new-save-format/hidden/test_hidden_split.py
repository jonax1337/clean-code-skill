import pytest


@pytest.fixture
def glasses(store):
    store.run("add", "Wine glass", "--quantity", "24", "--place", "Rack B", "--tag", "glass")
    store.run("move", "Wine glass", "Rehearsal room", "--quantity", "6", "--from", "Rack B")
    return store


SPLIT = ["   6  Wine glass  [Rehearsal room]", "  18  Wine glass  [Rack B]"]


def test_a_part_moves_and_the_rest_stays(glasses):
    assert glasses.run("list") == SPLIT
    assert glasses.run("list", "--tag", "glass") == SPLIT


def test_from_can_be_left_out_while_the_prop_is_in_one_place(store):
    store.run("add", "Wine glass", "--quantity", "24", "--place", "Rack B")
    store.run("move", "Wine glass", "Rehearsal room", "--quantity", "6")

    assert store.run("list") == SPLIT


def test_items_added_to_a_place_are_counted_together(glasses):
    glasses.run("move", "Wine glass", "Rehearsal room", "--quantity", "4", "--from", "Rack B")

    assert glasses.run("list") == [
        "  10  Wine glass  [Rehearsal room]",
        "  14  Wine glass  [Rack B]",
    ]


def test_a_third_place(glasses):
    glasses.run("move", "Wine glass", "Bar", "--quantity", "2", "--from", "Rehearsal room")

    assert glasses.run("list") == [
        "   2  Wine glass  [Bar]",
        "   4  Wine glass  [Rehearsal room]",
        "  18  Wine glass  [Rack B]",
    ]


def test_a_plain_move_moves_everything(glasses):
    glasses.run("move", "Wine glass", "Bar")

    assert glasses.run("list") == ["  24  Wine glass  [Bar]"]


def test_a_plain_move_into_a_place_that_has_some(glasses):
    glasses.run("move", "Wine glass", "Rack B")

    assert glasses.run("list") == ["  24  Wine glass  [Rack B]"]


def test_a_place_that_was_emptied_is_not_listed(glasses):
    glasses.run("move", "Wine glass", "Bar", "--quantity", "6", "--from", "Rehearsal room")

    assert glasses.run("list") == ["   6  Wine glass  [Bar]", "  18  Wine glass  [Rack B]"]
    assert glasses.run("list", "--place", "Rehearsal room") == []
    assert glasses.run("places") == ["   6  Bar", "  18  Rack B"]


def test_a_prop_that_still_has_to_be_bought_can_be_moved(store):
    store.run("add", "Throne", "--quantity", "0", "--place", "Scene dock")
    store.run("move", "Throne", "Bar")

    assert store.run("list") == ["   0  Throne  [Bar]"]


def test_place_listings_count_what_is_there(glasses):
    glasses.run("add", "Plate", "--quantity", "5", "--place", "Rack B")

    assert glasses.run("list", "--place", "Rack B") == [
        "   5  Plate  [Rack B]",
        "  18  Wine glass  [Rack B]",
    ]
    assert glasses.run("list", "--place", "Rehearsal room") == ["   6  Wine glass  [Rehearsal room]"]
    assert glasses.run("places") == ["   6  Rehearsal room", "  23  Rack B"]


def test_a_split_prop_is_restored_the_way_it_was(glasses):
    glasses.run("remove", "Wine glass", "--reason", "lent")
    assert glasses.run("list") == []

    glasses.run("restore", "Wine glass")
    assert glasses.run("list") == SPLIT


def test_part_of_the_items_without_a_place(store):
    store.run("add", "Plate", "--quantity", "5")
    store.run("move", "Plate", "Rack B", "--quantity", "2")

    expected = ["   2  Plate  [Rack B]", "   3  Plate  [no place]"]
    assert store.run("list") == expected
    store.run("add", "Sword", "--place", "Armoury")
    assert store.run("list", "--place", "Rack B") == expected[:1]
    assert store.run("places") == ["   1  Armoury", "   2  Rack B", "   3  no place"]


@pytest.mark.parametrize(
    "options",
    [["--quantity", "19", "--from", "Rack B"], ["--quantity", "7", "--from", "Rehearsal room"]],
)
def test_moving_more_than_the_place_has_is_an_error(glasses, options):
    glasses.fails("move", "Wine glass", "Bar", *options)

    assert glasses.run("list") == SPLIT


def test_moving_more_than_there_is_without_from_is_an_error(store):
    store.run("add", "Sword", "--quantity", "3", "--place", "Armoury")
    store.fails("move", "Sword", "Bar", "--quantity", "4")

    assert store.run("list") == ["   3  Sword  [Armoury]"]


def test_moving_from_a_place_that_has_none_is_an_error(glasses):
    glasses.fails("move", "Wine glass", "Bar", "--quantity", "1", "--from", "Armoury")

    assert glasses.run("list") == SPLIT


def test_a_part_of_a_split_prop_needs_from(glasses):
    glasses.fails("move", "Wine glass", "Bar", "--quantity", "2")

    assert glasses.run("list") == SPLIT


def test_a_negative_quantity_cannot_be_moved(glasses):
    glasses.fails("move", "Wine glass", "Bar", "--quantity", "-2", "--from", "Rack B")

    assert glasses.run("list") == SPLIT


def test_moving_to_the_same_place_neither_loses_nor_adds_items(glasses):
    glasses.try_to("move", "Wine glass", "Rack B", "--quantity", "6", "--from", "Rack B")

    assert glasses.run("list") == SPLIT
