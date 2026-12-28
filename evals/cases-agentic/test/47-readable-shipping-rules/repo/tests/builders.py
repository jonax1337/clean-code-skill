from datetime import date

from tendril.models import Address, Customer, Order, OrderLine, Product

HOME = Address("GB", "LS1 4AP")
ISLANDS = Address("GB", "ZE1 0AA")
ABROAD = Address("FR", "69002")


def product(**overrides) -> Product:
    values = {"sku": "SEED-MIX", "name": "Meadow seed mix", "price_cents": 1000, "weight_g": 500}
    return Product(**{**values, **overrides})


def order(*lines: OrderLine, address: Address = HOME, member: bool = False, discount_cents: int = 0) -> Order:
    return Order(
        reference="T-1",
        placed_on=date(2025, 3, 6),
        customer=Customer("Imogen Vale", member),
        address=address,
        lines=lines or (OrderLine(product(), 1),),
        discount_cents=discount_cents,
    )
