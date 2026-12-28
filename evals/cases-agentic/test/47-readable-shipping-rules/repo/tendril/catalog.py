import json
from datetime import date
from pathlib import Path
from typing import Any

from tendril.errors import CatalogError
from tendril.models import Address, Customer, Order, OrderLine, Product


def load_catalog(path: Path) -> dict[str, Product]:
    entries = json.loads(path.read_text(encoding="utf-8"))
    return {entry["sku"]: Product(**entry) for entry in entries}


def load_orders(path: Path, catalog: dict[str, Product]) -> list[Order]:
    entries = json.loads(path.read_text(encoding="utf-8"))
    return [_order_from(entry, catalog) for entry in entries]


def _order_from(entry: dict[str, Any], catalog: dict[str, Product]) -> Order:
    return Order(
        reference=entry["reference"],
        placed_on=date.fromisoformat(entry["placed_on"]),
        customer=Customer(**entry["customer"]),
        address=Address(**entry["address"]),
        lines=tuple(
            OrderLine(_product(catalog, sku, entry["reference"]), quantity)
            for sku, quantity in entry["items"].items()
        ),
        discount_cents=entry.get("discount_cents", 0),
    )


def _product(catalog: dict[str, Product], sku: str, reference: str) -> Product:
    if sku not in catalog:
        raise CatalogError(f"order {reference}: unknown product {sku}")
    return catalog[sku]
