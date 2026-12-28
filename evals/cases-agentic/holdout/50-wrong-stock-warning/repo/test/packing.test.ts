import assert from "node:assert/strict";
import { test } from "node:test";
import { packingList } from "../src/packing.ts";
import { order } from "./support.ts";

const lines = [
  { sku: "TEA-1", quantity: 10 },
  { sku: "TEA-2", quantity: 3, note: "gift boxes" },
];

test("the packing list has what is still to be sent", () => {
  const shipments = [{ shippedOn: "2025-03-04", items: [{ sku: "TEA-1", quantity: 4 }] }];
  assert.equal(
    packingList(order({ lines, shipments })),
    "ORD-1 Corner Deli\n6 x TEA-1\n3 x TEA-2 (gift boxes)",
  );
});

test("a complete order has nothing left to pack", () => {
  const shipments = [{ shippedOn: "2025-03-04", items: lines.map(({ sku, quantity }) => ({ sku, quantity })) }];
  assert.equal(packingList(order({ lines, shipments })), "ORD-1 Corner Deli\nNothing left to pack.");
});
