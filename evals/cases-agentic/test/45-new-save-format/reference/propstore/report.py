from collections import Counter

from propstore.inventory import Inventory


def list_lines(inventory: Inventory, place: str | None = None, tag: str | None = None) -> list[str]:
    """One line per prop and place, sorted by name."""
    props = [prop for prop in inventory.props if tag is None or tag in prop.tags]
    return [
        f"{holding.quantity:>4}  {prop.name}  [{holding.place_label}]"
        for prop in sorted(props, key=lambda prop: prop.name)
        for holding in prop.holdings
        if place is None or holding.place == place
    ]


def place_lines(inventory: Inventory) -> list[str]:
    """One line per place with the number of items in it, sorted by place."""
    totals: Counter[str] = Counter()
    for prop in inventory.props:
        for holding in prop.holdings:
            totals[holding.place_label] += holding.quantity
    return [f"{total:>4}  {place}" for place, total in sorted(totals.items())]


def removed_lines(inventory: Inventory) -> list[str]:
    """One line per removed prop, in the order they were removed."""
    return [f"{entry.prop.name}: {entry.reason}" for entry in inventory.removed]
