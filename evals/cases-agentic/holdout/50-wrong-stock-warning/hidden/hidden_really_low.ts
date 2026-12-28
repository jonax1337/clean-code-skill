import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { test } from "node:test";
import { recordShipment } from "../src/shipping.ts";
import { lowStockWarnings } from "../src/warnings.ts";
import { shipment, stockroomWith } from "./hidden_support.ts";

test("the warnings command still lists the products that are low", () => {
  const output = execFileSync(process.execPath, ["src/cli.ts", "warnings"], { encoding: "utf8" });
  assert.match(output, /^TEA-021 Rooibos: 12 available, reorder at 19$/m);
  assert.match(output, /^TEA-003 Assam: 26 available, reorder at 30$/m);
});

test("the rest of a partly shipped order still counts against the stock", () => {
  const before = stockroomWith({ "H-1": 76, "H-2": 100 }, [{ sku: "H-1", quantity: 40 }]);
  const after = recordShipment(before, "ORD-7", shipment({ sku: "H-1", quantity: 30 }));
  assert.deepEqual(lowStockWarnings(after), [{ sku: "H-1", name: "Green", available: 36, reorderPoint: 36 }]);
});

test("an order without a shipment reserves all of its bags", () => {
  const warnings = lowStockWarnings(stockroomWith({ "H-1": 100, "H-2": 50 }, [{ sku: "H-2", quantity: 21 }]));
  assert.deepEqual(warnings, [{ sku: "H-2", name: "Black", available: 29, reorderPoint: 30 }]);
});
