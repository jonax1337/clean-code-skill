import type { Product } from "./products.ts";

const DAYS_PER_WEEK = 7;
/** Cover for deliveries that arrive late. */
const SAFETY_DAYS = 5;

/** The stock level at which a product has to be reordered, in whole bags. */
export function reorderPoint(product: Product): number {
  const daysToCover = product.leadTimeDays + SAFETY_DAYS;
  return Math.ceil((product.weeklySales * daysToCover) / DAYS_PER_WEEK);
}
