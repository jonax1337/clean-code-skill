import { unshippedLines } from "./orders.ts";
import type { Order } from "./orders.ts";

/** The list the packers work from: a heading, then one line per item that still has to go out. */
export function packingList(order: Order): string {
  const items = unshippedLines(order).map(({ sku, quantity, note }) => {
    const item = `${quantity} x ${sku}`;
    return note === undefined ? item : `${item} (${note})`;
  });
  return [`${order.id} ${order.customer}`, ...(items.length > 0 ? items : ["Nothing left to pack."])].join("\n");
}
