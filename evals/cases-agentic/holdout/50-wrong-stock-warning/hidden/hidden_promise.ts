import assert from "node:assert/strict";
import { test } from "node:test";
import { shortagesFor } from "../src/promise.ts";
import { recordShipment } from "../src/shipping.ts";
import { shipment, stockroomWith } from "./hidden_support.ts";

const before = stockroomWith({ "H-1": 90 }, [{ sku: "H-1", quantity: 40 }]);
const after = recordShipment(before, "ORD-7", shipment({ sku: "H-1", quantity: 30 }));

test("a new order can have everything that is not set aside", () => {
  assert.deepEqual(shortagesFor(after, [{ sku: "H-1", quantity: 50 }]), []);
});

test("a new order cannot have the bags that are still to be sent", () => {
  assert.deepEqual(shortagesFor(after, [{ sku: "H-1", quantity: 51 }]), [
    { sku: "H-1", requested: 51, available: 50 },
  ]);
});
