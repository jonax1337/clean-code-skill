class PropstoreError(Exception):
    """A problem the user can do something about; the message is shown as it is."""


class UnknownProp(PropstoreError):
    def __init__(self, name: str) -> None:
        super().__init__(f"there is no prop called {name!r}")


class DuplicateProp(PropstoreError):
    def __init__(self, name: str) -> None:
        super().__init__(f"there already is a prop called {name!r}")


class InvalidQuantity(PropstoreError):
    pass


class UnknownOrigin(PropstoreError):
    """It is not clear which place the items should be taken from."""


class UnreadableFile(PropstoreError):
    pass
