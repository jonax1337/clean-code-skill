from tendril.errors import FreightRequired, ShippingError
from tendril.models import Order
from tendril.zones import zone_for

SERVICES = ("standard", "express")

MAX_PARCEL_WEIGHT_G = 30_000
LIGHT_WEIGHT_G = 2_000
MEDIUM_WEIGHT_G = 10_000

# Fees in cents for a light, medium and heavy parcel.
STANDARD_FEES = {"home": (490, 790, 1390), "islands": (490, 790, 1390), "abroad": (1290, 1890, 3290)}
EXPRESS_FEES = {"home": (1190, 1690, 2690), "abroad": (2490, 3490, 5490)}

FREE_FROM_CENTS = 7500
FREE_FROM_CENTS_FOR_MEMBERS = 4000
FREE_ABROAD_ABOVE_CENTS = 15_000

MEMBER_EXPRESS_DISCOUNT_PERCENT = 15
ISLAND_SURCHARGE_CENTS = 650
BULKY_SURCHARGE_CENTS = 900
MAX_BULKY_SURCHARGE_CENTS = 2700

# Earliest and latest delivery in working days.
STANDARD_DAYS = {"home": (1, 3), "islands": (3, 5), "abroad": (4, 7)}
EXPRESS_DAYS = {"home": (1, 1), "abroad": (2, 3)}
SLOW_HANDLING_WEIGHT_G = 20_000


def shipping_fee(order: Order, service: str = "standard") -> int:
    """Shipping fee for the order, in cents."""
    if not order.lines:
        return 0
    _require_known_service(service)
    if order.weight_g > MAX_PARCEL_WEIGHT_G:
        raise FreightRequired(
            f"order {order.reference} weighs {order.weight_g} g, parcels end at {MAX_PARCEL_WEIGHT_G} g"
        )

    zone = zone_for(order.address)
    fee = _express_fee(order, zone) if service == "express" else _standard_fee(order, zone)
    return fee + _bulky_surcharge(order)


def delivery_days(order: Order, service: str = "standard") -> tuple[int, int]:
    """Earliest and latest delivery, in working days after the order was placed."""
    _require_known_service(service)
    zone = zone_for(order.address)
    lead_days = max((line.product.lead_days or 0 for line in order.lines), default=0)
    has_bulky_item = any(line.product.bulky for line in order.lines)

    if service == "express":
        _require_express_zone(zone)
        earliest, latest = EXPRESS_DAYS[zone]
        if has_bulky_item:
            earliest += 1
            latest += 1
    else:
        earliest, latest = STANDARD_DAYS[zone]
        if has_bulky_item or order.weight_g > SLOW_HANDLING_WEIGHT_G:
            latest += 2 if zone == "abroad" else 1
        if order.customer.member and lead_days == 0:
            latest -= 1
    return earliest + lead_days, latest + lead_days


def _standard_fee(order: Order, zone: str) -> int:
    light, medium, heavy = STANDARD_FEES[zone]
    if _ships_free(order, zone):
        fee = 0
    elif order.weight_g <= LIGHT_WEIGHT_G:
        fee = light
    elif order.weight_g <= MEDIUM_WEIGHT_G:
        fee = medium
    else:
        fee = heavy
    return fee + ISLAND_SURCHARGE_CENTS if zone == "islands" else fee


def _ships_free(order: Order, zone: str) -> bool:
    goods_cents = order.subtotal_cents - order.discount_cents
    if zone == "abroad":
        return goods_cents > FREE_ABROAD_ABOVE_CENTS
    return goods_cents >= (FREE_FROM_CENTS_FOR_MEMBERS if order.customer.member else FREE_FROM_CENTS)


def _express_fee(order: Order, zone: str) -> int:
    _require_express_zone(zone)
    light, medium, heavy = EXPRESS_FEES[zone]
    # Unlike standard shipping, a parcel of exactly 2 kg or 10 kg already pays the next fee.
    if order.weight_g < LIGHT_WEIGHT_G:
        fee = light
    elif order.weight_g < MEDIUM_WEIGHT_G:
        fee = medium
    else:
        fee = heavy
    if order.customer.member:
        fee -= fee * MEMBER_EXPRESS_DISCOUNT_PERCENT // 100
    return fee


def _bulky_surcharge(order: Order) -> int:
    bulky_items = sum(line.quantity for line in order.lines if line.product.bulky)
    return min(bulky_items * BULKY_SURCHARGE_CENTS, MAX_BULKY_SURCHARGE_CENTS)


def _require_known_service(service: str) -> None:
    if service not in SERVICES:
        raise ShippingError(f"unknown service: {service}")


def _require_express_zone(zone: str) -> None:
    if zone == "islands":
        raise ShippingError("express is not available on the islands")
