export interface QuantityPrice {
  /** The smallest quantity this price applies to. */
  from: number;
  /** Price per unit in cents. */
  priceCents: number;
}

export interface Product {
  sku: string;
  barcode: string;
  name: string;
  /** Price per unit in cents. */
  priceCents: number;
  /** Lower prices for larger quantities; empty when there are none. */
  quantityPrices: QuantityPrice[];
}

/** The form SKUs have in the ERP: upper case, without surrounding spaces. */
export function normalizeSku(sku: string): string {
  return sku.trim().toUpperCase();
}
