import type { ProductCatalog } from "./catalog.ts";
import type { Product } from "./product.ts";

export interface Quote {
  sku: string;
  name: string;
  quantity: number;
  unitPriceCents: number;
  totalCents: number;
}

/** What the price check terminals show for a scanned product. */
export class PriceCheck {
  readonly #catalog: ProductCatalog;

  constructor(catalog: ProductCatalog) {
    this.#catalog = catalog;
  }

  async quote(barcode: string, quantity = 1): Promise<Quote> {
    if (!Number.isInteger(quantity) || quantity < 1) {
      throw new RangeError(`Not a quantity: ${quantity}`);
    }
    const product = await this.#catalog.requireByBarcode(barcode);
    const unitPriceCents = unitPrice(product, quantity);
    return { sku: product.sku, name: product.name, quantity, unitPriceCents, totalCents: unitPriceCents * quantity };
  }
}

/** The lowest price the quantity qualifies for. */
function unitPrice(product: Product, quantity: number): number {
  const reached = product.quantityPrices.filter((step) => step.from <= quantity);
  return Math.min(product.priceCents, ...reached.map((step) => step.priceCents));
}
