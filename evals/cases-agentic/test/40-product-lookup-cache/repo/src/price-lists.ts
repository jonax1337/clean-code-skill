import type { ProductCatalog } from "./catalog.ts";
import type { ErpClient } from "./erp-client.ts";
import { PriceListError } from "./errors.ts";
import { parseCents } from "./money.ts";

export interface ImportResult {
  changed: number;
  unchanged: number;
  /** SKUs on the list that the ERP does not have. */
  unknown: string[];
}

interface PriceRow {
  sku: string;
  priceCents: number;
}

/** Imports price lists with one `sku;price` row per line. */
export class PriceListImporter {
  readonly #catalog: ProductCatalog;
  readonly #erp: ErpClient;

  constructor(catalog: ProductCatalog, erp: ErpClient) {
    this.#catalog = catalog;
    this.#erp = erp;
  }

  async import(text: string): Promise<ImportResult> {
    const result: ImportResult = { changed: 0, unchanged: 0, unknown: [] };
    for (const { sku, priceCents } of parsePriceList(text)) {
      const product = await this.#catalog.findBySku(sku);
      if (product === null) {
        result.unknown.push(sku);
      } else if (product.priceCents === priceCents) {
        result.unchanged += 1;
      } else {
        await this.#erp.saveProduct({ ...product, priceCents });
        result.changed += 1;
      }
    }
    return result;
  }
}

/** Reads the whole list before anything is imported, so a typo in it changes no price. */
function parsePriceList(text: string): PriceRow[] {
  const rows: PriceRow[] = [];
  for (const [index, line] of text.split(/\r?\n/).entries()) {
    if (line.trim() === "") {
      continue;
    }
    const [sku = "", price = "", ...rest] = line.split(";");
    const priceCents = parseCents(price);
    if (sku.trim() === "" || priceCents === null || rest.length > 0) {
      throw new PriceListError(index + 1, line);
    }
    rows.push({ sku: sku.trim(), priceCents });
  }
  return rows;
}
