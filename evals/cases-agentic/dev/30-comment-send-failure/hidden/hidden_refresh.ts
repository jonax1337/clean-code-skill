import assert from "node:assert/strict";
import { test } from "node:test";
import { isPending, openedThread } from "./hidden_support.ts";

test("a refresh keeps the comment that is under way", async () => {
  const { badge, bodies, send, server, thread } = await openedThread();
  const post = await send("Seal replaced");
  server.addFromColleague("On my way");
  await thread.refresh();
  assert.deepEqual(bodies().toSorted(), ["On my way", "Ordered a new seal", "Pump is noisy", "Seal replaced"]);
  assert.equal(thread.getState().comments.filter(isPending).length, 1);
  assert.equal(badge(), thread.getState().total);

  await post.accept();
  assert.deepEqual(bodies().toSorted(), ["On my way", "Ordered a new seal", "Pump is noisy", "Seal replaced"]);
  assert.equal(thread.getState().total, 62);
  assert.equal(badge(), 62);
});

test("a refresh that already contains the comment does not show it twice", async () => {
  const { badge, bodies, send, thread } = await openedThread();
  const post = await send("Seal replaced");
  await post.storeOnly();
  await thread.refresh();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Seal replaced"]);
  assert.equal(thread.getState().total, 61);

  await post.accept();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Seal replaced"]);
  assert.equal(thread.getState().comments.some(isPending), false);
  assert.equal(thread.getState().total, 61);
  assert.equal(badge(), 61);
});

test("a failure after a refresh removes only the failed comment", async () => {
  const { badge, bodies, send, server, thread } = await openedThread();
  const post = await send("Seal replaced");
  server.addFromColleague("On my way");
  await thread.refresh();
  await post.fail();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "On my way"]);
  assert.equal(thread.getState().total, 61);
  assert.equal(badge(), 61);
});
