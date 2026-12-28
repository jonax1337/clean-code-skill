from tendril.errors import FreightRequired, ShippingError
from tendril.models import Order
from tendril.zones import zone_for


def shipping_fee(order: Order, service: str = "standard") -> int:
    """Shipping fee for the order, in cents."""
    w = order.weight_g
    z = zone_for(order.address)
    f = 0
    if len(order.lines) > 0:
        if service == "standard" or service == "express":
            if not w > 30000:
                if service == "standard":
                    if z == "home" or z == "islands":
                        if w <= 2000:
                            f = 490
                        elif w <= 10000:
                            f = 790
                        elif w <= 30000:
                            f = 1390
                        else:
                            f = 1990
                        if order.customer.member:
                            if order.subtotal_cents - order.discount_cents >= 4000:
                                f = 0
                        else:
                            if order.subtotal_cents - order.discount_cents >= 7500:
                                f = 0
                        if z == "islands":
                            f = f + 650
                    else:
                        if order.subtotal_cents - order.discount_cents > 15000:
                            f = 0
                        else:
                            if w <= 2000:
                                f = 1290
                            elif w <= 10000:
                                f = 1890
                            else:
                                f = 3290
                    n = 0
                    for l in order.lines:
                        if l.product.bulky:
                            n = n + l.quantity
                    if n > 0:
                        if n * 900 > 2700:
                            f = f + 2700
                        else:
                            f = f + n * 900
                else:
                    if z == "islands":
                        raise ShippingError("express is not available on the islands")
                    else:
                        if z == "home":
                            if w < 2000:
                                f = 1190
                            elif w < 10000:
                                f = 1690
                            else:
                                f = 2690
                        else:
                            if w < 2000:
                                f = 2490
                            elif w < 10000:
                                f = 3490
                            else:
                                f = 5490
                        if order.customer.member:
                            f = f - f * 15 // 100
                        n = 0
                        for l in order.lines:
                            if l.product.bulky:
                                n = n + l.quantity
                        if n > 0:
                            if n * 900 > 2700:
                                f = f + 2700
                            else:
                                f = f + n * 900
            else:
                raise FreightRequired(f"order {order.reference} weighs {w} g, parcels end at 30000 g")
        else:
            raise ShippingError(f"unknown service: {service}")
    return f


def delivery_days(order: Order, service: str = "standard") -> tuple[int, int]:
    """Earliest and latest delivery, in working days after the order was placed."""
    z = zone_for(order.address)
    x = 0
    for l in order.lines:
        if l.product.lead_days is not None:
            if l.product.lead_days > x:
                x = l.product.lead_days
    if service == "express":
        if z != "islands":
            if z == "home":
                d1 = 1
                d2 = 1
            else:
                d1 = 2
                d2 = 3
            if any(l.product.bulky for l in order.lines):
                d1 = d1 + 1
                d2 = d2 + 1
        else:
            raise ShippingError("express is not available on the islands")
    elif service == "standard":
        if z == "home":
            d1 = 1
            d2 = 3
            if any(l.product.bulky for l in order.lines) or order.weight_g > 20000:
                d2 = d2 + 1
        elif z == "islands":
            d1 = 3
            d2 = 5
            if any(l.product.bulky for l in order.lines) or order.weight_g > 20000:
                d2 = d2 + 1
        else:
            d1 = 4
            d2 = 7
            if any(l.product.bulky for l in order.lines) or order.weight_g > 20000:
                d2 = d2 + 2
        if order.customer.member:
            if x == 0:
                d2 = d2 - 1
    else:
        raise ShippingError(f"unknown service: {service}")
    return d1 + x, d2 + x
