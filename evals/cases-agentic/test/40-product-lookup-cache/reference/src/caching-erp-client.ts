import type { ErpClient } from "./erp-client.ts";
import type { Product } from "./product.ts";

type Lookup = Promise<Product | null>;

/**
 * Remembers the products the ERP has answered with, so that each is fetched once until something changes.
 *
 * Every change forgets all products: one change can affect lookups by SKU and by barcode, and changes are rare
 * compared to lookups. Only products are remembered, not failures or codes the ERP does not know.
 */
export class CachingErpClient implements ErpClient {
  readonly #erp: ErpClient;
  readonly #bySku = new Map<string, Lookup>();
  readonly #byBarcode = new Map<string, Lookup>();

  constructor(erp: ErpClient) {
    this.#erp = erp;
  }

  getProductBySku(sku: string): Promise<Product | null> {
    return remembered(this.#bySku, sku, () => this.#erp.getProductBySku(sku));
  }

  getProductByBarcode(barcode: string): Promise<Product | null> {
    return remembered(this.#byBarcode, barcode, () => this.#erp.getProductByBarcode(barcode));
  }

  saveProduct(product: Product): Promise<void> {
    return this.#change(() => this.#erp.saveProduct(product));
  }

  renameProduct(sku: string, newSku: string): Promise<void> {
    return this.#change(() => this.#erp.renameProduct(sku, newSku));
  }

  deleteProduct(sku: string): Promise<void> {
    return this.#change(() => this.#erp.deleteProduct(sku));
  }

  async #change(write: () => Promise<void>): Promise<void> {
    try {
      await write();
    } finally {
      // Only after the write, so that a lookup answered while it was under way is forgotten too. Also after a
      // failed one: a request that got no answer may still have changed the product.
      this.#bySku.clear();
      this.#byBarcode.clear();
    }
  }
}

/** The caller gets its own copy, because callers change the products they look up. */
async function remembered(lookups: Map<string, Lookup>, code: string, fetchProduct: () => Lookup): Lookup {
  const known = lookups.get(code);
  if (known !== undefined) {
    return structuredClone(await known);
  }
  const lookup = fetchProduct();
  lookups.set(code, lookup);
  let product: Product | null = null;
  try {
    product = await lookup;
  } finally {
    // A change may have cleared the map and a newer lookup may have taken this one's place.
    if (product === null && lookups.get(code) === lookup) {
      lookups.delete(code);
    }
  }
  return structuredClone(product);
}
