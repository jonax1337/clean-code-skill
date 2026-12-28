import type { Movement } from "./ledger.ts";
import { unshippedLines } from "./orders.ts";
import type { Order, Shipment } from "./orders.ts";
import { findOrder } from "./stockroom.ts";
import type { Stockroom } from "./stockroom.ts";

/** The stockroom after a shipment left: it is on the order, and its bags are out of the ledger. */
export function recordShipment(stockroom: Stockroom, orderId: string, shipment: Shipment): Stockroom {
  const order = findOrder(stockroom, orderId);
  if (order.status !== "open") {
    throw new Error(`Order ${orderId} is ${order.status}`);
  }
  const updated = withShipment(order, shipment);
  return {
    ...stockroom,
    orders: stockroom.orders.map((candidate) => (candidate === order ? updated : candidate)),
    movements: [...stockroom.movements, ...shipmentMovements(orderId, shipment)],
  };
}

function withShipment(order: Order, shipment: Shipment): Order {
  const updated: Order = { ...order, shipments: [...order.shipments, shipment] };
  return unshippedLines(updated).length === 0 ? { ...updated, status: "shipped" } : updated;
}

function shipmentMovements(orderId: string, shipment: Shipment): Movement[] {
  return shipment.items.map(({ sku, quantity }) => ({
    kind: "shipment",
    sku,
    quantity: -quantity,
    postedOn: shipment.shippedOn,
    reference: orderId,
  }));
}
