import type { Movement } from "../src/ledger.ts";
import type { Order } from "../src/orders.ts";
import type { Product } from "../src/products.ts";

export const assam: Product = { sku: "TEA-1", name: "Assam", weeklySales: 14, leadTimeDays: 10 };
export const mint: Product = { sku: "TEA-2", name: "Mint", weeklySales: 7, leadTimeDays: 2 };

export function receipt(sku: string, quantity: number): Movement {
  return { kind: "receipt", sku, quantity, postedOn: "2025-03-03", reference: "DN-1" };
}

export function order(overrides: Partial<Order> = {}): Order {
  return { id: "ORD-1", customer: "Corner Deli", status: "open", lines: [], shipments: [], ...overrides };
}
