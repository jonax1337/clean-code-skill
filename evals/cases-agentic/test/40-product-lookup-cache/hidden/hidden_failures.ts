import assert from "node:assert/strict";
import { test } from "node:test";
import { ErpError } from "../src/erp-client.ts";
import { createShopfloor } from "../src/shopfloor.ts";
import { HOSE_BARCODE, hose, ProbeErp } from "./hidden_support.ts";

test("a failed lookup by SKU is reported and the next one asks the ERP again", async () => {
  const erp = new ProbeErp(hose());
  const { catalog } = createShopfloor(erp);
  erp.failNextLookup();
  await assert.rejects(catalog.findBySku("HO-3000"), ErpError);
  assert.deepEqual(await catalog.findBySku("HO-3000"), hose());
});

test("a failed lookup by barcode is reported and the next one asks the ERP again", async () => {
  const erp = new ProbeErp(hose());
  const { catalog } = createShopfloor(erp);
  erp.failNextLookup();
  await assert.rejects(catalog.findByBarcode(HOSE_BARCODE), ErpError);
  assert.deepEqual(await catalog.findByBarcode(HOSE_BARCODE), hose());
});

test("a change the ERP refuses does not show in lookups", async () => {
  const erp = new ProbeErp(hose());
  const { catalog, maintenance } = createShopfloor(erp);
  await catalog.findBySku("HO-3000");
  await catalog.findByBarcode(HOSE_BARCODE);
  erp.failNextSaveOf("HO-3000");
  await assert.rejects(maintenance.changePrice("HO-3000", 1), ErpError);
  assert.deepEqual(await catalog.findBySku("HO-3000"), hose());
  assert.deepEqual(await catalog.findByBarcode(HOSE_BARCODE), hose());
  erp.failNextSaveOf("HO-3000");
  await assert.rejects(maintenance.changeBarcode("HO-3000", "4006001030099"), ErpError);
  assert.deepEqual(await catalog.findBySku("HO-3000"), hose());
  assert.deepEqual(await catalog.findByBarcode(HOSE_BARCODE), hose());
});
