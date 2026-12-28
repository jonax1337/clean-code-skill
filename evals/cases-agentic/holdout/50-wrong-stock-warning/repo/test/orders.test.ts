import assert from "node:assert/strict";
import { test } from "node:test";
import { unshippedLines } from "../src/orders.ts";
import { order } from "./support.ts";

test("without a shipment every line is still to be sent", () => {
  const lines = [{ sku: "TEA-1", quantity: 10 }];
  assert.deepEqual(unshippedLines(order({ lines })), lines);
});

test("shipped bags fill lines of the same tea from the top", () => {
  const partlySent = order({
    lines: [
      { sku: "TEA-1", quantity: 10 },
      { sku: "TEA-1", quantity: 6, note: "gift boxes" },
    ],
    shipments: [
      { shippedOn: "2025-03-04", items: [{ sku: "TEA-1", quantity: 8 }] },
      { shippedOn: "2025-03-06", items: [{ sku: "TEA-1", quantity: 4 }] },
    ],
  });
  assert.deepEqual(unshippedLines(partlySent), [{ sku: "TEA-1", quantity: 4, note: "gift boxes" }]);
});

test("a line that got more than was ordered is done", () => {
  const oversent = order({
    lines: [
      { sku: "TEA-1", quantity: 10 },
      { sku: "TEA-2", quantity: 3 },
    ],
    shipments: [{ shippedOn: "2025-03-04", items: [{ sku: "TEA-1", quantity: 12 }] }],
  });
  assert.deepEqual(unshippedLines(oversent), [{ sku: "TEA-2", quantity: 3 }]);
});
