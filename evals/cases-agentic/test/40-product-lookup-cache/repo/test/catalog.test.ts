import assert from "node:assert/strict";
import { test } from "node:test";
import { ProductNotFoundError } from "../src/errors.ts";
import { createShopfloor } from "../src/shopfloor.ts";
import { FakeErp, gloves, pottingSoil } from "./fake-erp.ts";

test("finds a product by its SKU, however it is typed", async () => {
  const { catalog } = createShopfloor(new FakeErp(gloves(), pottingSoil()));
  assert.deepEqual(await catalog.findBySku("GL-1040"), gloves());
  assert.deepEqual(await catalog.findBySku(" gl-1040 "), gloves());
});

test("finds a product by its barcode", async () => {
  const { catalog } = createShopfloor(new FakeErp(gloves(), pottingSoil()));
  assert.deepEqual(await catalog.findByBarcode("4006001022001"), pottingSoil());
});

test("a code that is not ours finds nothing", async () => {
  const { catalog } = createShopfloor(new FakeErp(gloves()));
  assert.equal(await catalog.findBySku("XX-1"), null);
  assert.equal(await catalog.findByBarcode("9990000000017"), null);
});

test("requiring an unknown product names the code", async () => {
  const { catalog } = createShopfloor(new FakeErp(gloves()));
  await assert.rejects(catalog.requireBySku("XX-1"), ProductNotFoundError);
  await assert.rejects(catalog.requireByBarcode("9990000000017"), /9990000000017/);
});
