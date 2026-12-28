class TendrilError(Exception):
    """Base class for everything a quote can fail with."""


class CatalogError(TendrilError):
    """An order refers to something the catalog does not have."""


class ShippingError(TendrilError):
    """The order cannot be shipped the way it was requested."""


class FreightRequired(ShippingError):
    """The order is too heavy for a parcel, so the office has to agree a fee."""
