from pathlib import Path

import pytest

from tendril.catalog import load_catalog, load_orders
from tendril.cli import main
from tendril.errors import CatalogError

DATA = Path(__file__).resolve().parent.parent / "data"


def test_prints_a_quote_per_order(capsys):
    exit_code = main([str(DATA / "orders.json"), "--catalog", str(DATA / "catalog.json")])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert [line for line in output.splitlines() if line.startswith("Order")] == [
        "Order T-2041",
        "Order T-2042",
        "Order T-2043",
    ]


def test_unknown_product_names_the_order_and_the_sku():
    catalog = load_catalog(DATA / "catalog.json")
    del catalog["TRELLIS"]

    with pytest.raises(CatalogError, match="T-2042: unknown product TRELLIS"):
        load_orders(DATA / "orders.json", catalog)
