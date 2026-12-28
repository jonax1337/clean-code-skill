import assert from "node:assert/strict";
import { test } from "node:test";
import { availableBySku } from "../src/availability.ts";
import type { Order } from "../src/orders.ts";
import { recordShipment } from "../src/shipping.ts";
import { shipment, stockroomWith } from "./hidden_support.ts";

test("a shipment counts once when the same tea is on the order twice", () => {
  const before = stockroomWith({ "H-1": 90 }, [
    { sku: "H-1", quantity: 20 },
    { sku: "H-1", quantity: 10, note: "gift boxes" },
  ]);
  const after = recordShipment(before, "ORD-7", shipment({ sku: "H-1", quantity: 12 }));
  assert.equal(availableBySku(after).get("H-1"), 60);
});

test("bags sent beyond the order do not come back as available stock", () => {
  const before = stockroomWith({ "H-1": 90, "H-2": 50 }, [
    { sku: "H-1", quantity: 10 },
    { sku: "H-2", quantity: 8 },
  ]);
  const after = recordShipment(before, "ORD-7", shipment({ sku: "H-1", quantity: 12 }));
  assert.equal(availableBySku(after).get("H-1"), 78);
  assert.equal(availableBySku(after).get("H-2"), 42);
});

test("bags sent beyond one order do not use up what is set aside for another", () => {
  const { orders, ...stock } = stockroomWith({ "H-1": 90 }, [
    { sku: "H-1", quantity: 10 },
    { sku: "H-2", quantity: 8 },
  ]);
  const other: Order = {
    id: "ORD-8",
    customer: "Station Kiosk",
    status: "open",
    lines: [{ sku: "H-1", quantity: 5 }],
    shipments: [],
  };
  const before = { ...stock, orders: [...orders, other] };
  const after = recordShipment(before, "ORD-7", shipment({ sku: "H-1", quantity: 12 }));
  assert.equal(availableBySku(after).get("H-1"), 73);
});
