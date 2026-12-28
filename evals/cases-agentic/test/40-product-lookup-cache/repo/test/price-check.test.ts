import assert from "node:assert/strict";
import { test } from "node:test";
import { ProductNotFoundError } from "../src/errors.ts";
import { createShopfloor } from "../src/shopfloor.ts";
import { FakeErp, pottingSoil } from "./fake-erp.ts";

test("quotes the price of a single unit", async () => {
  const { priceCheck } = createShopfloor(new FakeErp(pottingSoil()));
  assert.deepEqual(await priceCheck.quote("4006001022001"), {
    sku: "SO-2200",
    name: "Potting soil 40 l",
    quantity: 1,
    unitPriceCents: 800,
    totalCents: 800,
  });
});

test("larger quantities get the lower price they qualify for", async () => {
  const { priceCheck } = createShopfloor(new FakeErp(pottingSoil()));
  assert.equal((await priceCheck.quote("4006001022001", 2)).totalCents, 1600);
  assert.equal((await priceCheck.quote("4006001022001", 3)).totalCents, 2100);
  assert.equal((await priceCheck.quote("4006001022001", 12)).totalCents, 7200);
});

test("rejects a foreign barcode and a quantity that is none", async () => {
  const { priceCheck } = createShopfloor(new FakeErp(pottingSoil()));
  await assert.rejects(priceCheck.quote("9990000000017"), ProductNotFoundError);
  await assert.rejects(priceCheck.quote("4006001022001", 0), RangeError);
});
