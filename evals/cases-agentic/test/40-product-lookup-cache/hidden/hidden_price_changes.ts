import assert from "node:assert/strict";
import { test } from "node:test";
import { createShopfloor, type Shopfloor } from "../src/shopfloor.ts";
import { BULBS_BARCODE, bulbs, HOSE_BARCODE, hose, ProbeErp } from "./hidden_support.ts";

/** The hose's price through every way of looking it up; run once before a change, it also fills any cache. */
async function hosePrices({ catalog, priceCheck, labels }: Shopfloor) {
  return {
    sku: (await catalog.findBySku("HO-3000"))?.priceCents,
    typedSku: (await catalog.findBySku(" ho-3000"))?.priceCents,
    barcode: (await catalog.findByBarcode(HOSE_BARCODE))?.priceCents,
    quote: (await priceCheck.quote(HOSE_BARCODE)).unitPriceCents,
    label: (await labels.printLabel("ho-3000")).split("\n")[1],
  };
}

function everywhere(cents: number, label: string) {
  return { sku: cents, typedSku: cents, barcode: cents, quote: cents, label };
}

test("a changed price shows in every lookup right away, each time it changes", async () => {
  const shopfloor = createShopfloor(new ProbeErp(hose()));
  assert.deepEqual(await hosePrices(shopfloor), everywhere(2000, "20.00"));
  await shopfloor.maintenance.changePrice("HO-3000", 1800);
  assert.deepEqual(await hosePrices(shopfloor), everywhere(1800, "18.00"));
  await shopfloor.maintenance.changePrice("ho-3000", 1700);
  assert.deepEqual(await hosePrices(shopfloor), everywhere(1700, "17.00"));
});

test("an imported price list shows in every lookup right away", async () => {
  const shopfloor = createShopfloor(new ProbeErp(hose(), bulbs()));
  await hosePrices(shopfloor);
  await shopfloor.priceLists.import("ho-3000;15.00\nBU-4000;4.00\n");
  assert.deepEqual(await hosePrices(shopfloor), everywhere(1500, "15.00"));
});

test("rows imported before a refused one show too", async () => {
  const erp = new ProbeErp(hose(), bulbs());
  const shopfloor = createShopfloor(erp);
  await hosePrices(shopfloor);
  await shopfloor.catalog.findByBarcode(BULBS_BARCODE);
  erp.failNextSaveOf("BU-4000");
  await assert.rejects(shopfloor.priceLists.import("HO-3000;15.00\nBU-4000;3.50\n"));
  assert.deepEqual(await hosePrices(shopfloor), everywhere(1500, "15.00"));
  assert.equal((await shopfloor.catalog.findByBarcode(BULBS_BARCODE))?.priceCents, 400);
});
