import assert from "node:assert/strict";
import { test } from "node:test";
import { createShopfloor } from "../src/shopfloor.ts";
import { BULBS_BARCODE, bulbs, ProbeErp } from "./hidden_support.ts";

const REGULAR = `Tulip bulbs\n4.00\nfrom 5: 3.00\nBU-4000 | ${BULBS_BARCODE}`;
const HALF_PRICE = `Tulip bulbs\n2.00\nfrom 5: 1.50\nBU-4000 | ${BULBS_BARCODE}`;

test("clearance labels take the markdown off the regular price every time", async () => {
  const { labels } = createShopfloor(new ProbeErp(bulbs()));
  assert.equal(await labels.printLabel("BU-4000", { markdownPercent: 50 }), HALF_PRICE);
  assert.equal(await labels.printLabel("BU-4000", { markdownPercent: 50 }), HALF_PRICE);
  assert.equal(
    await labels.printSheet(["BU-4000", "BU-4000"], { markdownPercent: 50 }),
    `${HALF_PRICE}\n---\n${HALF_PRICE}`,
  );
});

test("regular labels, scans and the ERP keep the regular prices after a clearance label", async () => {
  const erp = new ProbeErp(bulbs());
  const { catalog, labels, maintenance, priceCheck } = createShopfloor(erp);
  await priceCheck.quote(BULBS_BARCODE);
  await labels.printLabel("BU-4000", { markdownPercent: 50 });
  assert.equal(await labels.printLabel("BU-4000"), REGULAR);
  assert.deepEqual(await catalog.findBySku("BU-4000"), bulbs());
  assert.equal((await priceCheck.quote(BULBS_BARCODE, 5)).totalCents, 1500);
  await maintenance.changeBarcode("BU-4000", "4006001040099");
  assert.deepEqual(await erp.getProductBySku("BU-4000"), { ...bulbs(), barcode: "4006001040099" });
});
