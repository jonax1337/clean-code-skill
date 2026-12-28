import { readFileSync } from "node:fs";
import { join } from "node:path";
import type { Movement } from "./ledger.ts";
import type { Order } from "./orders.ts";
import type { Product } from "./products.ts";

export interface Stockroom {
  products: Product[];
  movements: Movement[];
  orders: Order[];
}

/** Reads the nightly export of the shop from a directory. */
export function loadStockroom(directory: string): Stockroom {
  return {
    products: readJson<Product[]>(directory, "products.json"),
    movements: readJson<Movement[]>(directory, "movements.json"),
    orders: readJson<Order[]>(directory, "orders.json"),
  };
}

export function findOrder(stockroom: Stockroom, orderId: string): Order {
  const order = stockroom.orders.find((candidate) => candidate.id === orderId);
  if (order === undefined) {
    throw new Error(`Unknown order ${orderId}`);
  }
  return order;
}

function readJson<T>(directory: string, file: string): T {
  return JSON.parse(readFileSync(join(directory, file), "utf8")) as T;
}
