import assert from "node:assert/strict";
import { test } from "node:test";
import { onHandBySku } from "../src/ledger.ts";
import { packingList } from "../src/packing.ts";
import { reorderPoint } from "../src/reorder.ts";
import { recordShipment } from "../src/shipping.ts";
import { findOrder } from "../src/stockroom.ts";
import { black, green, shipment, stockroomWith } from "./hidden_support.ts";

test("the reorder point still covers lead time and safety days, rounded up", () => {
  assert.equal(reorderPoint(green), 36);
  assert.equal(reorderPoint(black), 30);
  assert.equal(reorderPoint({ ...green, weeklySales: 10, leadTimeDays: 4 }), 13);
});

test("a partial shipment leaves the shelf, and the packing list has the rest", () => {
  const before = stockroomWith({ "H-1": 90 }, [
    { sku: "H-1", quantity: 40 },
    { sku: "H-2", quantity: 2, note: "gift boxes" },
  ]);
  const after = recordShipment(before, "ORD-7", shipment({ sku: "H-1", quantity: 30 }));
  const order = findOrder(after, "ORD-7");
  assert.equal(onHandBySku(after.movements).get("H-1"), 60);
  assert.equal(order.status, "open");
  assert.equal(order.lines[0]?.quantity, 40);
  assert.equal(packingList(order), "ORD-7 Garden Cafe\n10 x H-1\n2 x H-2 (gift boxes)");
});
