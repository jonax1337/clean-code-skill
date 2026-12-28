import { availableBySku } from "./availability.ts";
import type { OrderLine } from "./orders.ts";
import type { Stockroom } from "./stockroom.ts";

export interface Shortage {
  sku: string;
  requested: number;
  available: number;
}

/** What a new order asks for beyond the available stock. Empty when we can promise all of it. */
export function shortagesFor(stockroom: Stockroom, lines: readonly OrderLine[]): Shortage[] {
  const available = availableBySku(stockroom);
  const requested = new Map<string, number>();
  for (const line of lines) {
    requested.set(line.sku, (requested.get(line.sku) ?? 0) + line.quantity);
  }
  return [...requested]
    .map(([sku, quantity]) => ({
      sku,
      requested: quantity,
      available: Math.max(0, available.get(sku) ?? 0),
    }))
    .filter((shortage) => shortage.requested > shortage.available);
}
