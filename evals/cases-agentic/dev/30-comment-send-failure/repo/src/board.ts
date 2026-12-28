import { Observable } from "./observable.ts";
import type { Priority, WorkOrder } from "./types.ts";

export interface BoardState {
  /** Sorted by priority, then by title. */
  orders: WorkOrder[];
}

const PRIORITY_RANK: Record<Priority, number> = { urgent: 0, normal: 1, low: 2 };

export class BoardStore extends Observable<BoardState> {
  constructor(orders: readonly WorkOrder[] = []) {
    super({ orders: sorted(orders) });
  }

  setOrders(orders: readonly WorkOrder[]): void {
    this.update({ orders: sorted(orders) });
  }

  /** Sets the number on the comment badge of one order. Orders that are not on the board are ignored. */
  setCommentCount(orderId: string, count: number): void {
    const { orders } = this.getState();
    const current = orders.find((order) => order.id === orderId);
    if (current === undefined || current.commentCount === count) {
      return;
    }
    this.update({
      orders: orders.map((order) => (order === current ? { ...order, commentCount: count } : order)),
    });
  }
}

function sorted(orders: readonly WorkOrder[]): WorkOrder[] {
  return orders.toSorted(
    (a, b) => PRIORITY_RANK[a.priority] - PRIORITY_RANK[b.priority] || compareText(a.title, b.title),
  );
}

function compareText(a: string, b: string): number {
  if (a === b) {
    return 0;
  }
  return a < b ? -1 : 1;
}
