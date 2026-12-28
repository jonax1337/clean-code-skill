import assert from "node:assert/strict";
import { test } from "node:test";
import { availableBySku } from "../src/availability.ts";
import { assam, mint, order, receipt } from "./support.ts";

test("open orders lower what is available", () => {
  const available = availableBySku({
    products: [assam, mint],
    movements: [receipt("TEA-1", 50), receipt("TEA-2", 20)],
    orders: [
      order({ lines: [{ sku: "TEA-1", quantity: 10 }] }),
      order({ id: "ORD-2", lines: [{ sku: "TEA-1", quantity: 5 }] }),
    ],
  });
  assert.deepEqual([...available], [["TEA-1", 35], ["TEA-2", 20]]);
});

test("cancelled orders reserve nothing", () => {
  const available = availableBySku({
    products: [assam],
    movements: [receipt("TEA-1", 50)],
    orders: [order({ status: "cancelled", lines: [{ sku: "TEA-1", quantity: 10 }] })],
  });
  assert.equal(available.get("TEA-1"), 50);
});

test("available stock is negative when more is promised than there is", () => {
  const available = availableBySku({
    products: [assam],
    movements: [receipt("TEA-1", 4)],
    orders: [order({ lines: [{ sku: "TEA-1", quantity: 10 }] })],
  });
  assert.equal(available.get("TEA-1"), -6);
});
