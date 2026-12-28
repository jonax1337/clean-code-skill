import assert from "node:assert/strict";
import { test } from "node:test";
import type { ProductCatalog } from "../src/catalog.ts";
import { createShopfloor } from "../src/shopfloor.ts";
import { BULBS_BARCODE, bulbs, HOSE_BARCODE, hose, ProbeErp, settle } from "./hidden_support.ts";

const LOOKUPS = {
  SKU: (catalog: ProductCatalog) => catalog.findBySku("HO-3000"),
  barcode: (catalog: ProductCatalog) => catalog.findByBarcode(HOSE_BARCODE),
};

const LOOKUPS_OF_NEW_PRODUCT = {
  SKU: (catalog: ProductCatalog) => catalog.findBySku("BU-4000"),
  barcode: (catalog: ProductCatalog) => catalog.findByBarcode(BULBS_BARCODE),
};

// What the overlapping lookup itself returns is open; the ones after the change have to see it. Neither side is
// awaited before the held request is released, so solutions that make one wait for the other pass as well.
for (const [code, find] of Object.entries(LOOKUPS)) {
  test(`a lookup by ${code} answered late does not bring back the old price`, async () => {
    const erp = new ProbeErp(hose());
    const { catalog, maintenance } = createShopfloor(erp);
    const release = erp.holdNextLookup();
    const overlapping = find(catalog);
    await settle();
    const change = maintenance.changePrice("HO-3000", 1800);
    await settle();
    release();
    await Promise.all([overlapping, change]);
    assert.equal((await find(catalog))?.priceCents, 1800);
  });

  test(`a lookup by ${code} during a price change does not keep the old price`, async () => {
    const erp = new ProbeErp(hose());
    const { catalog, maintenance } = createShopfloor(erp);
    await find(catalog);
    const release = erp.holdNextWrite();
    const change = maintenance.changePrice("HO-3000", 1800);
    await settle();
    const overlapping = find(catalog);
    await settle();
    release();
    await Promise.all([overlapping, change]);
    assert.equal((await find(catalog))?.priceCents, 1800);
  });

  test(`a lookup by ${code} answered late does not bring back a discontinued product`, async () => {
    const erp = new ProbeErp(hose());
    const { catalog, maintenance } = createShopfloor(erp);
    const release = erp.holdNextLookup();
    const overlapping = find(catalog);
    await settle();
    const change = maintenance.discontinue("HO-3000");
    await settle();
    release();
    await Promise.all([overlapping, change]);
    assert.equal(await find(catalog), null);
  });
}

for (const [code, find] of Object.entries(LOOKUPS_OF_NEW_PRODUCT)) {
  test(`a lookup by ${code} that finds nothing does not hide a product added meanwhile`, async () => {
    const erp = new ProbeErp(hose());
    const { catalog, maintenance } = createShopfloor(erp);
    const release = erp.holdNextLookup();
    const overlapping = find(catalog);
    await settle();
    const change = maintenance.addProduct(bulbs());
    await settle();
    release();
    await Promise.all([overlapping, change]);
    assert.deepEqual(await find(catalog), bulbs());
  });
}
