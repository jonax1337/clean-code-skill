import assert from "node:assert/strict";
import { test } from "node:test";
import { reorderPoint } from "../src/reorder.ts";
import { formatWarnings, lowStockWarnings } from "../src/warnings.ts";
import { assam, mint, order, receipt } from "./support.ts";

test("the reorder point covers the lead time and the safety days", () => {
  assert.equal(reorderPoint(assam), 30);
});

test("the reorder point is rounded up to whole bags", () => {
  assert.equal(reorderPoint({ ...mint, weeklySales: 8 }), 8);
  assert.equal(reorderPoint({ ...mint, weeklySales: 9 }), 9);
  assert.equal(reorderPoint({ ...mint, weeklySales: 10, leadTimeDays: 5 }), 15);
});

test("a product is listed when its available stock reaches the reorder point", () => {
  const stockroom = { products: [assam], orders: [order({ lines: [{ sku: "TEA-1", quantity: 10 }] })] };
  assert.deepEqual(lowStockWarnings({ ...stockroom, movements: [receipt("TEA-1", 41)] }), []);
  assert.deepEqual(lowStockWarnings({ ...stockroom, movements: [receipt("TEA-1", 40)] }), [
    { sku: "TEA-1", name: "Assam", available: 30, reorderPoint: 30 },
  ]);
});

test("the product furthest below its reorder point comes first", () => {
  const warnings = lowStockWarnings({
    products: [assam, mint],
    movements: [receipt("TEA-1", 28), receipt("TEA-2", 1)],
    orders: [],
  });
  assert.equal(
    formatWarnings(warnings),
    "TEA-2 Mint: 1 available, reorder at 7\nTEA-1 Assam: 28 available, reorder at 30",
  );
});

test("an empty list says so", () => {
  assert.equal(formatWarnings([]), "Nothing to reorder.");
});

test("a partly shipped order counts only with what is still to be sent", () => {
  const partlySent = order({
    lines: [{ sku: "TEA-1", quantity: 20 }],
    shipments: [{ shippedOn: "2025-03-04", items: [{ sku: "TEA-1", quantity: 15 }] }],
  });
  // 40 bags are left on the shelf and 5 of them are still to be sent.
  assert.deepEqual(
    lowStockWarnings({ products: [assam], movements: [receipt("TEA-1", 40)], orders: [partlySent] }),
    [],
  );
});
