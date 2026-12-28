import assert from "node:assert/strict";
import { test } from "node:test";
import { BoardStore } from "../src/board.ts";
import { workOrder } from "./fakes.ts";

test("orders are sorted by priority, then by title", () => {
  const board = new BoardStore([
    workOrder("a", { title: "Paint hallway", priority: "low" }),
    workOrder("b", { title: "Leaking valve", priority: "urgent" }),
    workOrder("c", { title: "Broken lamp" }),
    workOrder("d", { title: "Blocked drain" }),
  ]);
  assert.deepEqual(
    board.getState().orders.map((order) => order.id),
    ["b", "d", "c", "a"],
  );
});

test("a new comment count changes only that order", () => {
  const board = new BoardStore([workOrder("a"), workOrder("b", { commentCount: 2 })]);
  board.setCommentCount("a", 5);
  assert.deepEqual(
    board.getState().orders.map((order) => order.commentCount),
    [5, 2],
  );
});

test("subscribers only hear about counts that changed", () => {
  const board = new BoardStore([workOrder("a", { commentCount: 1 })]);
  const seen: (number | undefined)[] = [];
  const unsubscribe = board.subscribe((state) => seen.push(state.orders[0]?.commentCount));
  board.setCommentCount("a", 1);
  board.setCommentCount("elsewhere", 9);
  board.setCommentCount("a", 2);
  unsubscribe();
  board.setCommentCount("a", 3);
  assert.deepEqual(seen, [2]);
});
