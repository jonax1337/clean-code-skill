import type { ProductCatalog } from "./catalog.ts";
import type { ErpClient } from "./erp-client.ts";
import { DuplicateProductError } from "./errors.ts";
import { normalizeSku, type Product } from "./product.ts";

/** The changes buyers make to single products. */
export class ProductMaintenance {
  readonly #catalog: ProductCatalog;
  readonly #erp: ErpClient;

  constructor(catalog: ProductCatalog, erp: ErpClient) {
    this.#catalog = catalog;
    this.#erp = erp;
  }

  async addProduct(product: Product): Promise<void> {
    await this.#requireFreeSku(product.sku);
    await this.#requireFreeBarcode(product.barcode);
    await this.#erp.saveProduct({ ...product, sku: normalizeSku(product.sku) });
  }

  async changePrice(sku: string, priceCents: number): Promise<void> {
    const product = await this.#catalog.requireBySku(sku);
    product.priceCents = priceCents;
    await this.#erp.saveProduct(product);
  }

  async changeBarcode(sku: string, barcode: string): Promise<void> {
    const product = await this.#catalog.requireBySku(sku);
    await this.#requireFreeBarcode(barcode);
    product.barcode = barcode;
    await this.#erp.saveProduct(product);
  }

  async changeSku(sku: string, newSku: string): Promise<void> {
    const product = await this.#catalog.requireBySku(sku);
    await this.#requireFreeSku(newSku);
    await this.#erp.renameProduct(product.sku, normalizeSku(newSku));
  }

  async discontinue(sku: string): Promise<void> {
    const product = await this.#catalog.requireBySku(sku);
    await this.#erp.deleteProduct(product.sku);
  }

  async #requireFreeSku(sku: string): Promise<void> {
    if ((await this.#catalog.findBySku(sku)) !== null) {
      throw new DuplicateProductError(sku);
    }
  }

  async #requireFreeBarcode(barcode: string): Promise<void> {
    if ((await this.#catalog.findByBarcode(barcode)) !== null) {
      throw new DuplicateProductError(barcode);
    }
  }
}
