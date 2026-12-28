FORMAT_3 = {
    "version": 3,
    "props": [{"name": "Sword", "quantity": 1, "place": "Armoury", "tags": []}],
    "removed": [
        {
            "prop": {"name": "Vase", "quantity": 4, "place": "Rack A", "tags": ["fragile"]},
            "reason": "lent to the school",
        },
        {"prop": {"name": "Plate", "quantity": 3, "place": None, "tags": []}, "reason": "broken"},
    ],
}


def test_props_removed_before_the_upgrade_can_still_be_restored_and_split(store):
    store.write(FORMAT_3)
    assert store.run("removed") == ["Plate: broken", "Vase: lent to the school"]

    store.run("move", "Sword", "Bar")
    store.run("restore", "Vase")
    store.run("restore", "Plate")
    assert store.run("list") == [
        "   1  Sword  [Bar]",
        "   3  Plate  [no place]",
        "   4  Vase  [Rack A]",
    ]

    store.run("move", "Vase", "Bar", "--quantity", "1", "--from", "Rack A")
    assert store.run("list", "--tag", "fragile") == ["   1  Vase  [Bar]", "   3  Vase  [Rack A]"]


def test_of_two_removed_props_with_one_name_the_last_is_restored(store):
    vases = [
        {"prop": {"name": "Vase", "quantity": 4, "place": "Rack A", "tags": []}, "reason": "lent"},
        {"prop": {"name": "Vase", "quantity": 2, "place": "Rack B", "tags": []}, "reason": "broken"},
    ]
    store.write({"version": 3, "props": [], "removed": vases})

    store.run("restore", "Vase")

    assert store.run("list") == ["   2  Vase  [Rack B]"]
    assert store.run("removed") == ["Vase: lent"]
