import assert from "node:assert/strict";
import { test } from "node:test";
import { availableBySku } from "../src/availability.ts";
import { recordShipment } from "../src/shipping.ts";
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

test("sending a part of an order does not change what is available", () => {
  const before = {
    products: [assam, mint],
    movements: [receipt("TEA-1", 50), receipt("TEA-2", 20)],
    orders: [
      order({
        lines: [
          { sku: "TEA-1", quantity: 10 },
          { sku: "TEA-1", quantity: 6, note: "gift boxes" },
          { sku: "TEA-2", quantity: 3 },
        ],
      }),
    ],
  };
  const after = recordShipment(before, "ORD-1", {
    shippedOn: "2025-03-04",
    items: [{ sku: "TEA-1", quantity: 12 }],
  });
  assert.deepEqual([...availableBySku(before)], [["TEA-1", 34], ["TEA-2", 17]]);
  assert.deepEqual([...availableBySku(after)], [["TEA-1", 34], ["TEA-2", 17]]);
});

test("bags sent beyond the order only lower the stock on hand", () => {
  const available = availableBySku(
    recordShipment(
      {
        products: [assam, mint],
        movements: [receipt("TEA-1", 50), receipt("TEA-2", 20)],
        orders: [
          order({
            lines: [
              { sku: "TEA-1", quantity: 10 },
              { sku: "TEA-2", quantity: 3 },
            ],
          }),
        ],
      },
      "ORD-1",
      { shippedOn: "2025-03-04", items: [{ sku: "TEA-1", quantity: 12 }] },
    ),
  );
  assert.deepEqual([...available], [["TEA-1", 38], ["TEA-2", 17]]);
});
