import assert from "node:assert/strict";
import { test } from "node:test";
import { createShopfloor } from "../src/shopfloor.ts";
import { BULBS_BARCODE, bulbs, HOSE_BARCODE, hose, ProbeErp } from "./hidden_support.ts";

const NEW_BARCODE = "4006001030099";

test("a discontinued product is gone from both lookups, and its codes can be used again", async () => {
  const { catalog, maintenance } = createShopfloor(new ProbeErp(hose()));
  await catalog.findBySku("HO-3000");
  await catalog.findByBarcode(HOSE_BARCODE);
  await maintenance.discontinue("HO-3000");
  assert.equal(await catalog.findBySku("HO-3000"), null);
  assert.equal(await catalog.findByBarcode(HOSE_BARCODE), null);

  await maintenance.addProduct({ ...hose(), name: "Garden hose 25 m" });
  assert.equal((await catalog.findBySku("HO-3000"))?.name, "Garden hose 25 m");
  assert.equal((await catalog.findByBarcode(HOSE_BARCODE))?.name, "Garden hose 25 m");
});

test("a product with a new SKU is found under that one only", async () => {
  const { catalog, maintenance } = createShopfloor(new ProbeErp(hose()));
  assert.equal(await catalog.findBySku("HO-3001"), null);
  await catalog.findBySku("ho-3000");
  await catalog.findByBarcode(HOSE_BARCODE);
  await maintenance.changeSku("HO-3000", "ho-3001");
  const renamed = { ...hose(), sku: "HO-3001" };
  assert.equal(await catalog.findBySku("HO-3000"), null);
  assert.equal(await catalog.findBySku("ho-3000"), null);
  assert.deepEqual(await catalog.findBySku("HO-3001"), renamed);
  assert.deepEqual(await catalog.findByBarcode(HOSE_BARCODE), renamed);
});

test("a product with a new barcode is found under that one only", async () => {
  const { catalog, maintenance } = createShopfloor(new ProbeErp(hose()));
  assert.equal(await catalog.findByBarcode(NEW_BARCODE), null);
  await catalog.findBySku("HO-3000");
  await catalog.findByBarcode(HOSE_BARCODE);
  await maintenance.changeBarcode("HO-3000", NEW_BARCODE);
  const relabeled = { ...hose(), barcode: NEW_BARCODE };
  assert.equal(await catalog.findByBarcode(HOSE_BARCODE), null);
  assert.deepEqual(await catalog.findByBarcode(NEW_BARCODE), relabeled);
  assert.deepEqual(await catalog.findBySku("HO-3000"), relabeled);
});

test("a code that found nothing finds the product once it is added", async () => {
  const { catalog, maintenance, priceCheck } = createShopfloor(new ProbeErp(hose()));
  assert.equal(await catalog.findBySku("bu-4000"), null);
  assert.equal(await catalog.findBySku("BU-4000"), null);
  assert.equal(await catalog.findByBarcode(BULBS_BARCODE), null);
  await maintenance.addProduct({ ...bulbs(), sku: "bu-4000" });
  assert.deepEqual(await catalog.findBySku("bu-4000"), bulbs());
  assert.deepEqual(await catalog.findBySku("BU-4000"), bulbs());
  assert.equal((await priceCheck.quote(BULBS_BARCODE)).unitPriceCents, 400);
});
