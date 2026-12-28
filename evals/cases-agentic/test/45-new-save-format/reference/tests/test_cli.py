from propstore.cli import main


def test_list_shows_quantity_name_and_place(propstore):
    propstore("add", "Wine glass", "--quantity", "24", "--place", "Rack B")
    propstore("add", "Candlestick")

    assert propstore("list") == [
        "   1  Candlestick  [no place]",
        "  24  Wine glass  [Rack B]",
    ]


def test_a_prop_that_still_has_to_be_bought_is_listed_with_its_place(propstore):
    propstore("add", "Throne", "--quantity", "0", "--place", "Scene dock")

    assert propstore("list") == ["   0  Throne  [Scene dock]"]


def test_list_can_be_limited_to_a_place(propstore):
    propstore("add", "Wine glass", "--place", "Rack B")
    propstore("add", "Sword", "--place", "Armoury")

    assert propstore("list", "--place", "Armoury") == ["   1  Sword  [Armoury]"]


def test_list_can_be_limited_to_a_tag(propstore):
    propstore("add", "Wine glass", "--tag", "glass", "--tag", "fragile")
    propstore("add", "Sword", "--tag", "metal")

    assert propstore("list", "--tag", "fragile") == ["   1  Wine glass  [no place]"]


def test_move_puts_a_prop_in_another_place(propstore):
    propstore("add", "Sword", "--quantity", "3", "--place", "Armoury")

    propstore("move", "Sword", "Rack B")

    assert propstore("list") == ["   3  Sword  [Rack B]"]


def test_places_shows_how_many_items_are_in_each_place(propstore):
    propstore("add", "Wine glass", "--quantity", "24", "--place", "Rack B")
    propstore("add", "Plate", "--quantity", "6", "--place", "Rack B")
    propstore("add", "Sword", "--quantity", "2", "--place", "Armoury")

    assert propstore("places") == ["   2  Armoury", "  30  Rack B"]


def test_removed_props_are_listed_with_the_reason(propstore):
    propstore("add", "Vase")
    propstore("remove", "Vase", "--reason", "broken in act two")

    assert propstore("list") == []
    assert propstore("removed") == ["Vase: broken in act two"]


def test_a_mistake_is_reported_without_a_traceback(stock_file, capsys):
    assert main(["--file", str(stock_file), "move", "Sword", "Rack B"]) == 1

    assert capsys.readouterr().err == "propstore: there is no prop called 'Sword'\n"
    assert not stock_file.exists()


def test_part_of_a_prop_can_be_moved(propstore):
    propstore("add", "Wine glass", "--quantity", "24", "--place", "Rack B")

    propstore("move", "Wine glass", "Rehearsal room", "--quantity", "4")
    propstore("move", "Wine glass", "Rehearsal room", "--quantity", "2", "--from", "Rack B")

    assert propstore("list") == [
        "  18  Wine glass  [Rack B]",
        "   6  Wine glass  [Rehearsal room]",
    ]
    assert propstore("list", "--place", "Rack B") == ["  18  Wine glass  [Rack B]"]
    assert propstore("places") == ["  18  Rack B", "   6  Rehearsal room"]


def test_a_plain_move_brings_a_split_prop_together(propstore):
    propstore("add", "Wine glass", "--quantity", "24", "--place", "Rack B")
    propstore("move", "Wine glass", "Rehearsal room", "--quantity", "6")

    propstore("move", "Wine glass", "Bar")

    assert propstore("list") == ["  24  Wine glass  [Bar]"]


def test_a_place_that_is_emptied_is_no_longer_listed(propstore):
    propstore("add", "Sword", "--quantity", "3", "--place", "Armoury")

    propstore("move", "Sword", "Rack B", "--quantity", "3")

    assert propstore("list") == ["   3  Sword  [Rack B]"]
