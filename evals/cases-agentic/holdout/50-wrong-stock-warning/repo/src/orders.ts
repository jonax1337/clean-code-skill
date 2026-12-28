export type OrderStatus = "open" | "shipped" | "cancelled";

export interface OrderLine {
  sku: string;
  quantity: number;
  /** Packing instructions from the customer. */
  note?: string;
}

export interface ShippedItem {
  sku: string;
  quantity: number;
}

export interface Shipment {
  /** The day it left the house, as `YYYY-MM-DD`. */
  shippedOn: string;
  items: ShippedItem[];
}

export interface Order {
  id: string;
  customer: string;
  status: OrderStatus;
  lines: OrderLine[];
  shipments: Shipment[];
}

/** The lines that still have to be sent, with the quantity left. Shipped bags fill the lines from the top. */
export function unshippedLines(order: Order): OrderLine[] {
  const shipped = shippedBySku(order);
  const unshipped: OrderLine[] = [];
  for (const line of order.lines) {
    const alreadySent = Math.min(line.quantity, shipped.get(line.sku) ?? 0);
    shipped.set(line.sku, (shipped.get(line.sku) ?? 0) - alreadySent);
    if (alreadySent < line.quantity) {
      unshipped.push({ ...line, quantity: line.quantity - alreadySent });
    }
  }
  return unshipped;
}

function shippedBySku(order: Order): Map<string, number> {
  const shipped = new Map<string, number>();
  for (const item of order.shipments.flatMap((shipment) => shipment.items)) {
    shipped.set(item.sku, (shipped.get(item.sku) ?? 0) + item.quantity);
  }
  return shipped;
}
