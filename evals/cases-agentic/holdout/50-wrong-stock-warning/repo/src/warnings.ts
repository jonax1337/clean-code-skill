import { availableBySku } from "./availability.ts";
import { reorderPoint } from "./reorder.ts";
import type { Stockroom } from "./stockroom.ts";

export interface LowStockWarning {
  sku: string;
  name: string;
  available: number;
  reorderPoint: number;
}

/** The products to reorder, the ones furthest below their reorder point first. */
export function lowStockWarnings(stockroom: Stockroom): LowStockWarning[] {
  const available = availableBySku(stockroom);
  return stockroom.products
    .map((product) => ({
      sku: product.sku,
      name: product.name,
      available: available.get(product.sku) ?? 0,
      reorderPoint: reorderPoint(product),
    }))
    .filter((warning) => warning.available <= warning.reorderPoint)
    .sort((a, b) => a.available - a.reorderPoint - (b.available - b.reorderPoint));
}

export function formatWarnings(warnings: readonly LowStockWarning[]): string {
  if (warnings.length === 0) {
    return "Nothing to reorder.";
  }
  return warnings
    .map((item) => `${item.sku} ${item.name}: ${item.available} available, reorder at ${item.reorderPoint}`)
    .join("\n");
}
