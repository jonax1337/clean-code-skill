import type { ErpClient } from "./erp-client.ts";
import { ProductNotFoundError } from "./errors.ts";
import { normalizeSku, type Product } from "./product.ts";

/** Finds products by the codes people type and scan. */
export class ProductCatalog {
  readonly #erp: ErpClient;

  constructor(erp: ErpClient) {
    this.#erp = erp;
  }

  async findBySku(sku: string): Promise<Product | null> {
    return this.#erp.getProductBySku(normalizeSku(sku));
  }

  async findByBarcode(barcode: string): Promise<Product | null> {
    return this.#erp.getProductByBarcode(barcode.trim());
  }

  async requireBySku(sku: string): Promise<Product> {
    return found(await this.findBySku(sku), sku);
  }

  async requireByBarcode(barcode: string): Promise<Product> {
    return found(await this.findByBarcode(barcode), barcode);
  }
}

function found(product: Product | null, code: string): Product {
  if (product === null) {
    throw new ProductNotFoundError(code);
  }
  return product;
}
