import assert from "node:assert/strict";
import { test } from "node:test";
import { DuplicateProductError, ProductNotFoundError } from "../src/errors.ts";
import { createShopfloor } from "../src/shopfloor.ts";
import { FakeErp, gloves, pottingSoil } from "./fake-erp.ts";

test("adds a product with its SKU in the ERP's form", async () => {
  const erp = new FakeErp();
  await createShopfloor(erp).maintenance.addProduct({ ...gloves(), sku: "gl-1040" });
  assert.deepEqual(await erp.getProductBySku("GL-1040"), gloves());
});

test("refuses a product whose SKU or barcode is taken", async () => {
  const { maintenance } = createShopfloor(new FakeErp(gloves()));
  await assert.rejects(maintenance.addProduct({ ...pottingSoil(), sku: "gl-1040" }), DuplicateProductError);
  await assert.rejects(
    maintenance.addProduct({ ...pottingSoil(), barcode: gloves().barcode }),
    DuplicateProductError,
  );
});

test("changes a price and nothing else", async () => {
  const erp = new FakeErp(gloves());
  await createShopfloor(erp).maintenance.changePrice("gl-1040", 990);
  assert.deepEqual(await erp.getProductBySku("GL-1040"), { ...gloves(), priceCents: 990 });
});

test("changes a barcode unless another product has it", async () => {
  const erp = new FakeErp(gloves(), pottingSoil());
  const { maintenance } = createShopfloor(erp);
  await maintenance.changeBarcode("GL-1040", "4006001010411");
  assert.equal((await erp.getProductByBarcode("4006001010411"))?.sku, "GL-1040");
  await assert.rejects(maintenance.changeBarcode("GL-1040", pottingSoil().barcode), DuplicateProductError);
});

test("moves a product to a new SKU unless that is taken", async () => {
  const erp = new FakeErp(gloves(), pottingSoil());
  const { maintenance } = createShopfloor(erp);
  await maintenance.changeSku("GL-1040", "gl-1100");
  assert.deepEqual(await erp.getProductBySku("GL-1100"), { ...gloves(), sku: "GL-1100" });
  assert.equal(await erp.getProductBySku("GL-1040"), null);
  await assert.rejects(maintenance.changeSku("GL-1100", "SO-2200"), DuplicateProductError);
});

test("discontinues a product", async () => {
  const erp = new FakeErp(gloves());
  const { maintenance } = createShopfloor(erp);
  await maintenance.discontinue("GL-1040");
  assert.equal(await erp.getProductBySku("GL-1040"), null);
  await assert.rejects(maintenance.discontinue("GL-1040"), ProductNotFoundError);
});
