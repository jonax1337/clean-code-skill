import assert from "node:assert/strict";
import { test } from "node:test";
import { HttpBoard } from "../src/board.js";
import { BoardError } from "../src/errors.js";

test("setValve posts to the valve", async () => {
  const requests = [];
  const board = new HttpBoard("http://board", async (url, { method }) => {
    requests.push(`${method} ${url}`);
    return { ok: true, status: 200 };
  });
  await board.setValve(3, true);
  await board.setValve(3, false);
  assert.deepEqual(requests, ["POST http://board/valves/3/open", "POST http://board/valves/3/close"]);
});

test("setValve reports a refusal", async () => {
  const board = new HttpBoard("http://board", async () => ({ ok: false, status: 409 }));
  await assert.rejects(board.setValve(3, true), new BoardError("board answered 409 for valve 3"));
});

test("setValve reports a board that does not answer and keeps the cause", async () => {
  const cause = new TypeError("fetch failed");
  const board = new HttpBoard("http://board", async () => {
    throw cause;
  });
  await assert.rejects(
    board.setValve(3, true),
    (error) => error instanceof BoardError && error.cause === cause,
  );
});
