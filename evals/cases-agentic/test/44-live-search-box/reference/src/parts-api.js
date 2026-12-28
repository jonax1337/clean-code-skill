import { ApiError } from "./errors.js";

const PAGE_SIZE = 20;

/**
 * @typedef {object} Part
 * @property {string} sku
 * @property {string} name
 * @property {number} priceCents
 * @property {number} stock
 */

/** Client for the parts API; see the README for the endpoint. */
export function createPartsApi({ fetch, baseUrl }) {
  /**
   * One page of hits: the first, or the one a `cursor` from the same search leads to.
   *
   * @returns {Promise<{ parts: Part[], nextCursor: string | null }>}
   */
  async function searchParts({ query, inStockOnly, cursor = null, signal }) {
    const params = new URLSearchParams({ q: query, limit: String(PAGE_SIZE) });
    if (inStockOnly) {
      params.set("in_stock", "1");
    }
    if (cursor !== null) {
      params.set("cursor", cursor);
    }
    const response = await fetch(`${baseUrl}/parts?${params}`, { signal });
    if (!response.ok) {
      throw new ApiError(response.status);
    }
    const body = await response.json();
    return { parts: body.items.map(toPart), nextCursor: body.next_cursor };
  }

  return { searchParts };
}

function toPart(item) {
  return { sku: item.sku, name: item.name, priceCents: item.price_cents, stock: item.stock };
}
