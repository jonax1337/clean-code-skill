import type { Product } from "./product.ts";

/** The product records in the ERP. Lookups resolve to `null` when there is no such product. */
export interface ErpClient {
  getProductBySku(sku: string): Promise<Product | null>;
  getProductByBarcode(barcode: string): Promise<Product | null>;
  /** Creates the product, or replaces the one with the same SKU. */
  saveProduct(product: Product): Promise<void>;
  /** Moves a product to a new SKU; everything else about it stays. */
  renameProduct(sku: string, newSku: string): Promise<void>;
  deleteProduct(sku: string): Promise<void>;
}

export class ErpError extends Error {
  override name = "ErpError";
}

export class HttpErpClient implements ErpClient {
  readonly #baseUrl: string;
  readonly #fetch: typeof fetch;

  constructor(baseUrl: string, fetchFunction: typeof fetch = fetch) {
    this.#baseUrl = baseUrl;
    this.#fetch = fetchFunction;
  }

  getProductBySku(sku: string): Promise<Product | null> {
    return this.#getProduct(productPath(sku));
  }

  getProductByBarcode(barcode: string): Promise<Product | null> {
    return this.#getProduct(`/barcodes/${encodeURIComponent(barcode)}/product`);
  }

  async saveProduct(product: Product): Promise<void> {
    await this.#send("PUT", productPath(product.sku), product);
  }

  async renameProduct(sku: string, newSku: string): Promise<void> {
    await this.#send("POST", `${productPath(sku)}/rename`, { sku: newSku });
  }

  async deleteProduct(sku: string): Promise<void> {
    await this.#send("DELETE", productPath(sku));
  }

  async #getProduct(path: string): Promise<Product | null> {
    const response = await this.#request("GET", path);
    if (response.status === 404) {
      return null;
    }
    requireOk(response, "GET", path);
    return (await response.json()) as Product;
  }

  async #send(method: string, path: string, body?: unknown): Promise<void> {
    requireOk(await this.#request(method, path, body), method, path);
  }

  async #request(method: string, path: string, body?: unknown): Promise<Response> {
    try {
      return await this.#fetch(`${this.#baseUrl}${path}`, {
        method,
        headers: { "content-type": "application/json" },
        body: body === undefined ? null : JSON.stringify(body),
      });
    } catch (error) {
      throw new ErpError(`${method} ${path} got no answer`, { cause: error });
    }
  }
}

function productPath(sku: string): string {
  return `/products/${encodeURIComponent(sku)}`;
}

function requireOk(response: Response, method: string, path: string): void {
  if (!response.ok) {
    throw new ErpError(`${method} ${path} answered ${response.status}`);
  }
}
