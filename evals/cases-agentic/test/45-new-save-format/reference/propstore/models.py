from dataclasses import dataclass, field

NO_PLACE = "no place"


@dataclass
class Holding:
    """How many of a prop are in one place. `place` is None for the ones that have no place."""

    quantity: int
    place: str | None

    @property
    def place_label(self) -> str:
        return self.place or NO_PLACE


@dataclass
class Prop:
    """A prop has at least one holding, and at most one for each place."""

    name: str
    holdings: list[Holding]
    tags: list[str] = field(default_factory=list)

    @property
    def quantity(self) -> int:
        return sum(holding.quantity for holding in self.holdings)

    def put(self, quantity: int, place: str | None) -> None:
        for holding in self.holdings:
            if holding.place == place:
                holding.quantity += quantity
                return
        self.holdings.append(Holding(quantity, place))


@dataclass
class RemovedProp:
    prop: Prop
    reason: str
