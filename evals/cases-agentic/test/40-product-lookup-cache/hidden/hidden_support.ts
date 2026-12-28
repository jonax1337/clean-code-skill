import { ErpError, type ErpClient } from "../src/erp-client.ts";
import type { Product } from "../src/product.ts";

/**
 * An ERP in memory that counts lookups and can fail or hold back single requests. A held lookup has already read
 * the record and only its answer is late; a held write has not been applied yet.
 */
export class ProbeErp implements ErpClient {
  lookups = 0;
  #failingLookups = 0;
  #failingSaveOf: string | null = null;
  #heldLookup: Promise<void> | null = null;
  #heldWrite: Promise<void> | null = null;
  readonly #products = new Map<string, Product>();

  constructor(...products: Product[]) {
    for (const product of products) {
      this.#products.set(product.sku, structuredClone(product));
    }
  }

  failNextLookup(): void {
    this.#failingLookups = 1;
  }

  failNextSaveOf(sku: string): void {
    this.#failingSaveOf = sku;
  }

  /** Holds back the next lookup's answer until the returned function is called. */
  holdNextLookup(): () => void {
    const { promise, resolve } = Promise.withResolvers<void>();
    this.#heldLookup = promise;
    return resolve;
  }

  /** Holds back the next write until the returned function is called. */
  holdNextWrite(): () => void {
    const { promise, resolve } = Promise.withResolvers<void>();
    this.#heldWrite = promise;
    return resolve;
  }

  getProductBySku(sku: string): Promise<Product | null> {
    return this.#answer(this.#products.get(sku));
  }

  getProductByBarcode(barcode: string): Promise<Product | null> {
    return this.#answer([...this.#products.values()].find((product) => product.barcode === barcode));
  }

  async saveProduct(product: Product): Promise<void> {
    const sent = structuredClone(product);
    await this.#beforeWrite();
    if (this.#failingSaveOf === sent.sku) {
      this.#failingSaveOf = null;
      throw new ErpError(`PUT /products/${sent.sku} answered 503`);
    }
    this.#products.set(sent.sku, sent);
  }

  async renameProduct(sku: string, newSku: string): Promise<void> {
    await this.#beforeWrite();
    const product = this.#products.get(sku);
    if (product === undefined) {
      throw new ErpError(`POST /products/${sku}/rename answered 404`);
    }
    this.#products.delete(sku);
    this.#products.set(newSku, { ...product, sku: newSku });
  }

  async deleteProduct(sku: string): Promise<void> {
    await this.#beforeWrite();
    this.#products.delete(sku);
  }

  async #answer(product: Product | undefined): Promise<Product | null> {
    const answer = structuredClone(product ?? null);
    this.lookups += 1;
    if (this.#failingLookups > 0) {
      this.#failingLookups -= 1;
      throw new ErpError("GET answered 503");
    }
    const held = this.#heldLookup;
    this.#heldLookup = null;
    await held;
    return answer;
  }

  async #beforeWrite(): Promise<void> {
    const held = this.#heldWrite;
    this.#heldWrite = null;
    await held;
  }
}

/** Lets everything that can proceed without a held request do so. */
export async function settle(): Promise<void> {
  for (let turn = 0; turn < 50; turn += 1) {
    await new Promise((resolve) => setImmediate(resolve));
  }
}

export const HOSE_BARCODE = "4006001030006";
export const BULBS_BARCODE = "4006001040005";

export function hose(): Product {
  return { sku: "HO-3000", barcode: HOSE_BARCODE, name: "Garden hose 20 m", priceCents: 2000, quantityPrices: [] };
}

export function bulbs(): Product {
  return {
    sku: "BU-4000",
    barcode: BULBS_BARCODE,
    name: "Tulip bulbs",
    priceCents: 400,
    quantityPrices: [{ from: 5, priceCents: 300 }],
  };
}
