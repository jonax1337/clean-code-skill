import { onHandBySku } from "./ledger.ts";
import { reservedBySku } from "./reservations.ts";
import type { Stockroom } from "./stockroom.ts";

/** What can still be sold per SKU. Negative when more is promised than there is on the shelf. */
export function availableBySku(stockroom: Stockroom): Map<string, number> {
  const onHand = onHandBySku(stockroom.movements);
  const reserved = reservedBySku(stockroom.orders);
  return new Map(
    stockroom.products.map(({ sku }) => [sku, (onHand.get(sku) ?? 0) - (reserved.get(sku) ?? 0)]),
  );
}
