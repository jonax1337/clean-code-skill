export type MovementKind = "receipt" | "shipment" | "adjustment";

export interface Movement {
  kind: MovementKind;
  sku: string;
  /** Positive when bags come in, negative when they go out. */
  quantity: number;
  /** The day it was posted, as `YYYY-MM-DD`. */
  postedOn: string;
  /** Delivery note, order id or the reason of an adjustment. */
  reference: string;
}

/** The bags on the shelf per SKU. */
export function onHandBySku(movements: readonly Movement[]): Map<string, number> {
  const onHand = new Map<string, number>();
  for (const { sku, quantity } of movements) {
    onHand.set(sku, (onHand.get(sku) ?? 0) + quantity);
  }
  return onHand;
}
