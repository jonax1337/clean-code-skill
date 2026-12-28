from collections.abc import Iterable

from propstore.errors import DuplicateProp, InvalidQuantity, UnknownProp
from propstore.models import Prop, RemovedProp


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
        self.props.append(Prop(name, quantity, place, list(tags)))

    def move(self, name: str, place: str) -> None:
        self.find(name).place = place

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
