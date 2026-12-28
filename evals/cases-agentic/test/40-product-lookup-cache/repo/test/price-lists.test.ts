import assert from "node:assert/strict";
import { test } from "node:test";
import { PriceListError } from "../src/errors.ts";
import { createShopfloor } from "../src/shopfloor.ts";
import { FakeErp, gloves, pottingSoil } from "./fake-erp.ts";

test("imports the prices that differ and reports the rest", async () => {
  const erp = new FakeErp(gloves(), pottingSoil());
  const result = await createShopfloor(erp).priceLists.import("gl-1040;11.90\r\nSO-2200;8\r\n\r\nXX-1;5.00\r\n");
  assert.deepEqual(result, { changed: 1, unchanged: 1, unknown: ["XX-1"] });
  assert.equal((await erp.getProductBySku("GL-1040"))?.priceCents, 1190);
});

test("a malformed line changes no price at all", async () => {
  const erp = new FakeErp(gloves());
  const { priceLists } = createShopfloor(erp);
  await assert.rejects(priceLists.import("GL-1040;11.90\nSO-2200;8,50"), PriceListError);
  assert.equal((await erp.getProductBySku("GL-1040"))?.priceCents, 1250);
});
