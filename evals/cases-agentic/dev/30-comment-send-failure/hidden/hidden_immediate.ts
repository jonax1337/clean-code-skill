import assert from "node:assert/strict";
import { test } from "node:test";
import { isPending, openedThread, settled, viewer } from "./hidden_support.ts";

test("the comment is in the thread and the composer empty before the server answers", async () => {
  const { badge, bodies, send, thread } = await openedThread();
  await send("  Seal replaced \n");
  const state = thread.getState();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Seal replaced"]);
  assert.equal(isPending(state.comments[2]), true);
  assert.equal(isPending(state.comments[0]), false);
  assert.equal(state.comments[2]?.author.id, viewer.id);
  assert.equal(state.draft, "");
  assert.equal(badge(), state.total, "badge and title show the same number");
});

test("the UI hears about it without waiting for the server", async () => {
  const { thread } = await openedThread();
  thread.setDraft("Seal replaced");
  const seen: boolean[] = [];
  thread.subscribe((state) => seen.push(state.draft === "" && isPending(state.comments[2])));
  void thread.send();
  await settled();
  assert.equal(seen.at(-1), true);
});

test("the confirmed comment takes the place of the pending one", async () => {
  const { badge, bodies, send, server, thread } = await openedThread();
  await (await send("Seal replaced")).accept();
  const state = thread.getState();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Seal replaced"]);
  assert.equal(state.comments[2]?.id, server.stored[2]?.id);
  assert.equal(state.comments.some(isPending), false);
  assert.equal(state.total, 61);
  assert.equal(badge(), 61);
  assert.equal(state.sending, false);
  assert.equal(state.error, null);
});
