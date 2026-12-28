import { unshippedLines } from "./orders.ts";
import type { Order } from "./orders.ts";

/** The bags set aside for open orders per SKU. What was already sent is off the shelf and not set aside. */
export function reservedBySku(orders: readonly Order[]): Map<string, number> {
  const reserved = new Map<string, number>();
  for (const order of orders) {
    if (order.status !== "open") {
      continue;
    }
    for (const line of unshippedLines(order)) {
      reserved.set(line.sku, (reserved.get(line.sku) ?? 0) + line.quantity);
    }
  }
  return reserved;
}
