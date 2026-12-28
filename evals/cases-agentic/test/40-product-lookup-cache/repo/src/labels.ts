import type { ProductCatalog } from "./catalog.ts";
import { formatCents } from "./money.ts";
import type { Product } from "./product.ts";

export interface LabelOptions {
  /** Takes this percentage off every price on the label, for clearance shelves. */
  markdownPercent?: number;
}

/** Shelf labels as the text the label printer takes. */
export class LabelPrinter {
  readonly #catalog: ProductCatalog;

  constructor(catalog: ProductCatalog) {
    this.#catalog = catalog;
  }

  async printLabel(sku: string, options: LabelOptions = {}): Promise<string> {
    const product = await this.#catalog.requireBySku(sku);
    const { markdownPercent = 0 } = options;
    if (markdownPercent > 0) {
      product.priceCents = markedDown(product.priceCents, markdownPercent);
      for (const step of product.quantityPrices) {
        step.priceCents = markedDown(step.priceCents, markdownPercent);
      }
    }
    return renderLabel(product);
  }

  /** The labels of a whole shelf, in the given order, separated by a cut mark. */
  async printSheet(skus: readonly string[], options: LabelOptions = {}): Promise<string> {
    const labels: string[] = [];
    for (const sku of skus) {
      labels.push(await this.printLabel(sku, options));
    }
    return labels.join("\n---\n");
  }
}

function markedDown(cents: number, percent: number): number {
  return Math.round((cents * (100 - percent)) / 100);
}

function renderLabel(product: Product): string {
  return [
    product.name,
    formatCents(product.priceCents),
    ...product.quantityPrices.map((step) => `from ${step.from}: ${formatCents(step.priceCents)}`),
    `${product.sku} | ${product.barcode}`,
  ].join("\n");
}
