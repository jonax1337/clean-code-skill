export interface Product {
  sku: string;
  name: string;
  /** Bags sold per week, averaged over the last quarter. */
  weeklySales: number;
  /** Days between ordering from the supplier and the delivery. */
  leadTimeDays: number;
}
