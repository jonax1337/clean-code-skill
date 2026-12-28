from dataclasses import dataclass, field


@dataclass
class Prop:
    name: str
    quantity: int = 1
    place: str | None = None
    tags: list[str] = field(default_factory=list)


@dataclass
class RemovedProp:
    prop: Prop
    reason: str
