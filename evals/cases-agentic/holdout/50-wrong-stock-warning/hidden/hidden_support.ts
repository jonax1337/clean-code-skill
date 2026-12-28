import type { Movement } from "../src/ledger.ts";
import type { Order, OrderLine, ShippedItem } from "../src/orders.ts";
import type { Product } from "../src/products.ts";
import type { Stockroom } from "../src/stockroom.ts";

/** Reorder points: green 36, black 30. */
export const green: Product = { sku: "H-1", name: "Green", weeklySales: 21, leadTimeDays: 7 };
export const black: Product = { sku: "H-2", name: "Black", weeklySales: 14, leadTimeDays: 10 };

export function stockroomWith(received: Record<string, number>, lines: OrderLine[]): Stockroom {
  const movements = Object.entries(received).map(
    ([sku, quantity]): Movement => ({
      kind: "receipt",
      sku,
      quantity,
      postedOn: "2025-02-03",
      reference: "DN-7",
    }),
  );
  const order: Order = { id: "ORD-7", customer: "Garden Cafe", status: "open", lines, shipments: [] };
  return { products: [green, black], movements, orders: [order] };
}

export function shipment(...items: ShippedItem[]) {
  return { shippedOn: "2025-02-05", items };
}
