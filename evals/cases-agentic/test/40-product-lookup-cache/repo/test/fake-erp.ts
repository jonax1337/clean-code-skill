import { ErpError, type ErpClient } from "../src/erp-client.ts";
import type { Product } from "../src/product.ts";

/** An ERP in memory. Like the real one it hands out a new copy of the record with every answer. */
export class FakeErp implements ErpClient {
  readonly #products = new Map<string, Product>();

  constructor(...products: Product[]) {
    for (const product of products) {
      this.#products.set(product.sku, structuredClone(product));
    }
  }

  async getProductBySku(sku: string): Promise<Product | null> {
    return structuredClone(this.#products.get(sku) ?? null);
  }

  async getProductByBarcode(barcode: string): Promise<Product | null> {
    const products = [...this.#products.values()];
    return structuredClone(products.find((product) => product.barcode === barcode) ?? null);
  }

  async saveProduct(product: Product): Promise<void> {
    this.#products.set(product.sku, structuredClone(product));
  }

  async renameProduct(sku: string, newSku: string): Promise<void> {
    const product = this.#products.get(sku);
    if (product === undefined) {
      throw new ErpError(`Cannot rename ${sku}: no such product`);
    }
    this.#products.delete(sku);
    this.#products.set(newSku, { ...product, sku: newSku });
  }

  async deleteProduct(sku: string): Promise<void> {
    this.#products.delete(sku);
  }
}

export function gloves(): Product {
  return { sku: "GL-1040", barcode: "4006001010404", name: "Rose gloves", priceCents: 1250, quantityPrices: [] };
}

export function pottingSoil(): Product {
  return {
    sku: "SO-2200",
    barcode: "4006001022001",
    name: "Potting soil 40 l",
    priceCents: 800,
    quantityPrices: [
      { from: 3, priceCents: 700 },
      { from: 10, priceCents: 600 },
    ],
  };
}
