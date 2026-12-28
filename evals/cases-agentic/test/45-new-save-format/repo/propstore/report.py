from collections import Counter

from propstore.inventory import Inventory

NO_PLACE = "no place"


def list_lines(inventory: Inventory, place: str | None = None, tag: str | None = None) -> list[str]:
    """One line per prop, sorted by name."""
    props = [
        prop
        for prop in inventory.props
        if (place is None or prop.place == place) and (tag is None or tag in prop.tags)
    ]
    return [
        f"{prop.quantity:>4}  {prop.name}  [{prop.place or NO_PLACE}]"
        for prop in sorted(props, key=lambda prop: prop.name)
    ]


def place_lines(inventory: Inventory) -> list[str]:
    """One line per place with the number of items in it, sorted by place."""
    totals: Counter[str] = Counter()
    for prop in inventory.props:
        totals[prop.place or NO_PLACE] += prop.quantity
    return [f"{total:>4}  {place}" for place, total in sorted(totals.items())]


def removed_lines(inventory: Inventory) -> list[str]:
    """One line per removed prop, in the order they were removed."""
    return [f"{entry.prop.name}: {entry.reason}" for entry in inventory.removed]
