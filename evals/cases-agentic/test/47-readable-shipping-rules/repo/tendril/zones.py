from tendril.models import Address

HOME_COUNTRY = "GB"
ISLAND_PREFIXES = ("HS", "IM", "KW", "ZE")


def zone_for(address: Address) -> str:
    """The shipping zone of an address: `home`, `islands` or `abroad`."""
    if address.country != HOME_COUNTRY:
        return "abroad"
    if address.postal_code.upper().startswith(ISLAND_PREFIXES):
        return "islands"
    return "home"
