import assert from "node:assert/strict";
import { test } from "node:test";
import { shortagesFor } from "../src/promise.ts";
import { assam, mint, order, receipt } from "./support.ts";

const stockroom = {
  products: [assam, mint],
  movements: [receipt("TEA-1", 50), receipt("TEA-2", 5)],
  orders: [order({ lines: [{ sku: "TEA-1", quantity: 10 }] })],
};

test("an order within the available stock has no shortages", () => {
  assert.deepEqual(shortagesFor(stockroom, [{ sku: "TEA-1", quantity: 40 }]), []);
});

test("lines of the same tea are added up before they are compared", () => {
  const lines = [
    { sku: "TEA-2", quantity: 3 },
    { sku: "TEA-2", quantity: 4, note: "gift boxes" },
  ];
  assert.deepEqual(shortagesFor(stockroom, lines), [{ sku: "TEA-2", requested: 7, available: 5 }]);
});
