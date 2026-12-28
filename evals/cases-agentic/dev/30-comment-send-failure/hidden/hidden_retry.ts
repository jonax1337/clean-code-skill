import assert from "node:assert/strict";
import { test } from "node:test";
import { isPending, openedThread, timeout } from "./hidden_support.ts";

test("pressing Send again after a failure sends the comment", async () => {
  const { badge, bodies, pressSend, send, thread } = await openedThread();
  await (await send("Seal replaced")).fail();
  const retry = await pressSend();
  assert.equal(isPending(thread.getState().comments[2]), true);
  assert.equal(thread.getState().draft, "");
  assert.equal(thread.getState().error, null);

  await retry.accept();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Seal replaced"]);
  assert.equal(thread.getState().comments.some(isPending), false);
  assert.equal(thread.getState().total, 61);
  assert.equal(badge(), 61);
  assert.equal(thread.getState().sending, false);
});

test("a retry after a lost answer does not create a second comment", async () => {
  const { bodies, pressSend, send, server, thread } = await openedThread();
  const post = await send("Seal replaced");
  await post.storeOnly();
  await post.fail(timeout());
  await (await pressSend()).accept();
  assert.equal(server.stored.length, 3);
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Seal replaced"]);
  assert.equal(thread.getState().total, 61);
});

test("the same holds when a refresh shows the comment before the retry", async () => {
  const { badge, bodies, pressSend, send, server, thread } = await openedThread();
  const post = await send("Seal replaced");
  await post.storeOnly();
  await post.fail(timeout());
  await thread.refresh();
  await (await pressSend()).accept();
  assert.equal(server.stored.length, 3);
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Seal replaced"]);
  assert.equal(thread.getState().total, 61);
  assert.equal(badge(), 61);
});

test("the same holds when another comment was sent in between", async () => {
  const { bodies, pressSend, send, server, thread } = await openedThread();
  const first = await send("Seal replaced");
  const second = await send("Pressure is fine");
  await second.accept();
  await first.storeOnly();
  await first.fail(timeout());
  assert.equal(thread.getState().draft.trim(), "Seal replaced");
  const retry = await pressSend();
  await retry.accept();
  assert.equal(server.stored.length, 4);
  assert.deepEqual(bodies().slice(2).toSorted(), ["Pressure is fine", "Seal replaced"]);
});
