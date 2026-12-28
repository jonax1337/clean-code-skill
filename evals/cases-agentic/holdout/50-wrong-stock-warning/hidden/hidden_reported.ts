import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { test } from "node:test";
import { recordShipment } from "../src/shipping.ts";
import { lowStockWarnings } from "../src/warnings.ts";
import { shipment, stockroomWith } from "./hidden_support.ts";

test("the warnings command does not list the products that are well stocked", () => {
  const output = execFileSync(process.execPath, ["src/cli.ts", "warnings"], { encoding: "utf8" });
  assert.doesNotMatch(output, /Sencha/);
  assert.doesNotMatch(output, /Earl Grey/);
});

test("sending a part of an order does not put a product on the list", () => {
  const before = stockroomWith({ "H-1": 90, "H-2": 100 }, [{ sku: "H-1", quantity: 40 }]);
  assert.deepEqual(lowStockWarnings(before), []);
  const after = recordShipment(before, "ORD-7", shipment({ sku: "H-1", quantity: 30 }));
  assert.deepEqual(lowStockWarnings(after), []);
});
