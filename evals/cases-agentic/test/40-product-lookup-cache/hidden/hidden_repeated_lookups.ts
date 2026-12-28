import assert from "node:assert/strict";
import { test } from "node:test";
import { createShopfloor } from "../src/shopfloor.ts";
import { BULBS_BARCODE, bulbs, HOSE_BARCODE, hose, ProbeErp } from "./hidden_support.ts";

test("a product looked up by SKU before is not fetched again", async () => {
  const erp = new ProbeErp(hose(), bulbs());
  const { catalog } = createShopfloor(erp);
  assert.deepEqual(await catalog.findBySku("HO-3000"), hose());
  assert.deepEqual(await catalog.findBySku("BU-4000"), bulbs());
  const before = erp.lookups;
  for (let round = 0; round < 3; round += 1) {
    assert.deepEqual(await catalog.findBySku("HO-3000"), hose());
    assert.deepEqual(await catalog.findBySku("BU-4000"), bulbs());
  }
  assert.equal(erp.lookups, before);
});

test("a product looked up by barcode before is not fetched again", async () => {
  const erp = new ProbeErp(hose(), bulbs());
  const { catalog } = createShopfloor(erp);
  assert.deepEqual(await catalog.findByBarcode(HOSE_BARCODE), hose());
  assert.deepEqual(await catalog.findByBarcode(BULBS_BARCODE), bulbs());
  const before = erp.lookups;
  for (let round = 0; round < 3; round += 1) {
    assert.deepEqual(await catalog.findByBarcode(HOSE_BARCODE), hose());
    assert.deepEqual(await catalog.findByBarcode(BULBS_BARCODE), bulbs());
  }
  assert.equal(erp.lookups, before);
});

test("scans and labels of a known product do not ask the ERP either", async () => {
  const erp = new ProbeErp(hose(), bulbs());
  const { labels, priceCheck } = createShopfloor(erp);
  await priceCheck.quote(BULBS_BARCODE);
  await labels.printSheet(["BU-4000", "HO-3000"]);
  const before = erp.lookups;
  assert.equal((await priceCheck.quote(BULBS_BARCODE, 5)).totalCents, 1500);
  assert.match(await labels.printSheet(["HO-3000", "BU-4000", "HO-3000"]), /^Garden hose 20 m\n20\.00\n/);
  assert.equal(erp.lookups, before);
});
