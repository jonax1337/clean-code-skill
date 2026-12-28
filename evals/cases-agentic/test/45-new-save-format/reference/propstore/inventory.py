from collections.abc import Iterable

from propstore.errors import DuplicateProp, InvalidQuantity, UnknownOrigin, UnknownProp
from propstore.models import Holding, Prop, RemovedProp


class Inventory:
    """The props of one group. Names are unique among the props that have not been removed."""

    def __init__(self, props: Iterable[Prop] = (), removed: Iterable[RemovedProp] = ()) -> None:
        self.props = list(props)
        self.removed = list(removed)

    def find(self, name: str) -> Prop:
        for prop in self.props:
            if prop.name == name:
                return prop
        raise UnknownProp(name)

    def add(
        self, name: str, quantity: int = 1, place: str | None = None, tags: Iterable[str] = ()
    ) -> None:
        if quantity < 0:
            raise InvalidQuantity(f"the quantity cannot be negative, got {quantity}")
        self._require_free(name)
        self.props.append(Prop(name, [Holding(quantity, place)], list(tags)))

    def move(
        self, name: str, place: str, quantity: int | None = None, origin: str | None = None
    ) -> None:
        """Move `quantity` items from `origin` to `place`; without either, move the prop from everywhere.

        `origin` is a place as it is listed, so NO_PLACE stands for the items without one.
        """
        prop = self.find(name)
        if quantity is None and origin is None:
            prop.holdings = [Holding(prop.quantity, place)]
            return
        source = _holding_to_take_from(prop, origin)
        if quantity is None:
            quantity = source.quantity
        elif not 1 <= quantity <= source.quantity:
            raise InvalidQuantity(
                f"cannot move {quantity} of {name!r}: there are {source.quantity} in {source.place_label!r}"
            )
        source.quantity -= quantity
        if source.quantity == 0:
            prop.holdings.remove(source)
        prop.put(quantity, place)

    def remove(self, name: str, reason: str) -> None:
        prop = self.find(name)
        self.props.remove(prop)
        self.removed.append(RemovedProp(prop, reason))

    def restore(self, name: str) -> None:
        """Bring back the prop of that name that was removed last."""
        self._require_free(name)
        for entry in reversed(self.removed):
            if entry.prop.name == name:
                self.removed.remove(entry)
                self.props.append(entry.prop)
                return
        raise UnknownProp(name)

    def _require_free(self, name: str) -> None:
        if any(prop.name == name for prop in self.props):
            raise DuplicateProp(name)


def _holding_to_take_from(prop: Prop, origin: str | None) -> Holding:
    if origin is None:
        if len(prop.holdings) > 1:
            raise UnknownOrigin(f"{prop.name!r} is in several places; say which one with --from")
        return prop.holdings[0]
    for holding in prop.holdings:
        if holding.place_label == origin:
            return holding
    raise UnknownOrigin(f"there is no {prop.name!r} in {origin!r}")
