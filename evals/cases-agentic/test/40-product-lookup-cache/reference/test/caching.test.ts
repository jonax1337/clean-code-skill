import assert from "node:assert/strict";
import { test } from "node:test";
import { ErpError } from "../src/erp-client.ts";
import type { Product } from "../src/product.ts";
import { createShopfloor } from "../src/shopfloor.ts";
import { FakeErp, gloves, pottingSoil } from "./fake-erp.ts";

/** Counts lookups, and can fail requests or hold back the answer to a lookup. */
class ObservedErp extends FakeErp {
  lookups = 0;
  failing = false;
  held: Promise<void> | null = null;

  override async getProductBySku(sku: string): Promise<Product | null> {
    return this.#answer(await super.getProductBySku(sku));
  }

  override async getProductByBarcode(barcode: string): Promise<Product | null> {
    return this.#answer(await super.getProductByBarcode(barcode));
  }

  override async saveProduct(product: Product): Promise<void> {
    this.#failIfAsked();
    await super.saveProduct(product);
  }

  async #answer(product: Product | null): Promise<Product | null> {
    this.lookups += 1;
    this.#failIfAsked();
    await this.held;
    return product;
  }

  #failIfAsked(): void {
    if (this.failing) {
      throw new ErpError("The ERP is restarting");
    }
  }
}

test("a product is fetched once per code, also by lookups at the same time", async () => {
  const erp = new ObservedErp(gloves());
  const { catalog } = createShopfloor(erp);
  await Promise.all([catalog.findBySku("GL-1040"), catalog.findBySku("gl-1040")]);
  assert.deepEqual(await catalog.findBySku("GL-1040"), gloves());
  assert.equal(erp.lookups, 1);

  await catalog.findByBarcode(gloves().barcode);
  assert.deepEqual(await catalog.findByBarcode(gloves().barcode), gloves());
  assert.equal(erp.lookups, 2);
});

test("a new price shows in lookups by SKU and by barcode", async () => {
  const { catalog, maintenance, priceLists } = createShopfloor(new FakeErp(gloves()));
  const prices = async () => [
    (await catalog.findBySku("GL-1040"))?.priceCents,
    (await catalog.findByBarcode(gloves().barcode))?.priceCents,
  ];
  assert.deepEqual(await prices(), [1250, 1250]);
  await maintenance.changePrice("GL-1040", 990);
  assert.deepEqual(await prices(), [990, 990]);
  await priceLists.import("GL-1040;11.90");
  assert.deepEqual(await prices(), [1190, 1190]);
});

test("a product is no longer found under codes it has lost", async () => {
  const { catalog, maintenance } = createShopfloor(new FakeErp(gloves()));
  await catalog.findBySku("GL-1040");
  await catalog.findByBarcode(gloves().barcode);

  await maintenance.changeSku("GL-1040", "GL-1100");
  assert.equal(await catalog.findBySku("GL-1040"), null);
  assert.equal((await catalog.findByBarcode(gloves().barcode))?.sku, "GL-1100");

  await maintenance.changeBarcode("GL-1100", "4006001010411");
  assert.equal(await catalog.findByBarcode(gloves().barcode), null);

  await maintenance.discontinue("GL-1100");
  assert.equal(await catalog.findBySku("GL-1100"), null);
  assert.equal(await catalog.findByBarcode("4006001010411"), null);
});

test("a code that found nothing finds the product added later", async () => {
  const { catalog, maintenance } = createShopfloor(new FakeErp());
  assert.equal(await catalog.findBySku("GL-1040"), null);
  assert.equal(await catalog.findByBarcode(gloves().barcode), null);
  await maintenance.addProduct(gloves());
  assert.deepEqual(await catalog.findBySku("GL-1040"), gloves());
  assert.deepEqual(await catalog.findByBarcode(gloves().barcode), gloves());
});

test("a failed lookup is tried again the next time", async () => {
  const erp = new ObservedErp(gloves());
  const { catalog } = createShopfloor(erp);
  erp.failing = true;
  await assert.rejects(catalog.findBySku("GL-1040"), ErpError);
  erp.failing = false;
  assert.deepEqual(await catalog.findBySku("GL-1040"), gloves());
});

test("a price change the ERP refuses does not show", async () => {
  const erp = new ObservedErp(gloves());
  const { catalog, maintenance } = createShopfloor(erp);
  await catalog.findBySku("GL-1040");
  erp.failing = true;
  await assert.rejects(maintenance.changePrice("GL-1040", 990), ErpError);
  erp.failing = false;
  assert.deepEqual(await catalog.findBySku("GL-1040"), gloves());
});

test("a clearance label leaves the regular prices alone", async () => {
  const { labels } = createShopfloor(new FakeErp(pottingSoil()));
  const regular = await labels.printLabel("SO-2200");
  await labels.printLabel("SO-2200", { markdownPercent: 25 });
  assert.equal(await labels.printLabel("SO-2200"), regular);
});

test("an answer from before a price change is not remembered after it", async () => {
  const erp = new ObservedErp(gloves());
  const { catalog, maintenance } = createShopfloor(erp);
  let release = () => {};
  erp.held = new Promise((resolve) => {
    release = resolve;
  });
  const early = catalog.findByBarcode(gloves().barcode);
  erp.held = null;
  await maintenance.changePrice("GL-1040", 990);
  release();
  await early;
  assert.equal((await catalog.findByBarcode(gloves().barcode))?.priceCents, 990);
});
