import assert from "node:assert/strict";
import { test } from "node:test";
import { availableBySku } from "../src/availability.ts";
import { recordShipment } from "../src/shipping.ts";
import { shipment, stockroomWith } from "./hidden_support.ts";

test("available stock stays the same while an order goes out in parts", () => {
  let stockroom = stockroomWith({ "H-1": 90, "H-2": 50 }, [
    { sku: "H-1", quantity: 40 },
    { sku: "H-2", quantity: 8 },
  ]);
  for (const sent of [
    shipment({ sku: "H-1", quantity: 15 }),
    shipment({ sku: "H-1", quantity: 5 }, { sku: "H-2", quantity: 8 }),
    shipment({ sku: "H-1", quantity: 20 }),
  ]) {
    stockroom = recordShipment(stockroom, "ORD-7", sent);
    const available = availableBySku(stockroom);
    assert.equal(available.get("H-1"), 50);
    assert.equal(available.get("H-2"), 42);
  }
  assert.equal(stockroom.orders[0]?.status, "shipped");
});
