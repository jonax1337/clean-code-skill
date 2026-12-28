import assert from "node:assert/strict";
import { test } from "node:test";
import { onHandBySku } from "../src/ledger.ts";
import { recordShipment } from "../src/shipping.ts";
import type { Stockroom } from "../src/stockroom.ts";
import { assam, order, receipt } from "./support.ts";

const stockroom: Stockroom = {
  products: [assam],
  movements: [receipt("TEA-1", 50)],
  orders: [order({ lines: [{ sku: "TEA-1", quantity: 10 }] })],
};

test("a shipment is on the order and out of the ledger", () => {
  const shipment = { shippedOn: "2025-03-04", items: [{ sku: "TEA-1", quantity: 4 }] };
  const after = recordShipment(stockroom, "ORD-1", shipment);
  assert.deepEqual(after.orders[0]?.shipments, [shipment]);
  assert.equal(after.orders[0]?.status, "open");
  assert.equal(onHandBySku(after.movements).get("TEA-1"), 46);
});

test("the shipment that completes an order closes it", () => {
  const after = recordShipment(stockroom, "ORD-1", {
    shippedOn: "2025-03-04",
    items: [{ sku: "TEA-1", quantity: 10 }],
  });
  assert.equal(after.orders[0]?.status, "shipped");
});

test("only open orders can be shipped", () => {
  const cancelled = { ...stockroom, orders: [order({ status: "cancelled" })] };
  assert.throws(
    () => recordShipment(cancelled, "ORD-1", { shippedOn: "2025-03-04", items: [] }),
    /ORD-1 is cancelled/,
  );
});
