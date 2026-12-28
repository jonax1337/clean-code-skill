import assert from "node:assert/strict";
import { test } from "node:test";
import { isPending, isRecoverable, openedThread } from "./hidden_support.ts";

test("a failure does not touch a later comment that is still under way", async () => {
  const { badge, bodies, send, thread } = await openedThread();
  const first = await send("Seal replaced");
  const second = await send("Pressure is fine");
  await first.fail();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Pressure is fine"]);
  assert.equal(isPending(thread.getState().comments[2]), true);
  assert.equal(thread.getState().sending, true, "one send is still waiting for its answer");
  assert.ok(isRecoverable(thread.getState(), "Seal replaced"));

  await second.accept();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Pressure is fine"]);
  assert.equal(thread.getState().total, 61);
  assert.equal(badge(), 61);
  assert.equal(thread.getState().sending, false);
  assert.ok(isRecoverable(thread.getState(), "Seal replaced"));
});

test("a late failure does not remove a comment that was confirmed in the meantime", async () => {
  const { badge, bodies, send, thread } = await openedThread();
  const first = await send("Seal replaced");
  const second = await send("Pressure is fine");
  await second.accept();
  await first.fail();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal", "Pressure is fine"]);
  assert.equal(thread.getState().total, 61);
  assert.equal(badge(), 61);
  assert.equal(thread.getState().sending, false);
  assert.ok(isRecoverable(thread.getState(), "Seal replaced"));
});

test("a failure keeps both the failed text and the text typed in the meantime", async () => {
  const { bodies, send, thread } = await openedThread();
  const post = await send("Seal replaced");
  thread.setDraft("Pressure is");
  await post.fail();
  assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal"]);
  assert.ok(isRecoverable(thread.getState(), "Seal replaced"), "the failed text is recoverable");
  assert.ok(thread.getState().draft.includes("Pressure is"), "the newer text is still in the composer");
});

test("when two sends fail, neither text is lost", async () => {
  for (const firstAnswered of [0, 1]) {
    const { badge, bodies, send, thread } = await openedThread();
    const posts = [await send("Seal replaced"), await send("Pressure is fine")];
    await posts[firstAnswered]?.fail();
    await posts[1 - firstAnswered]?.fail();
    assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal"]);
    assert.ok(isRecoverable(thread.getState(), "Seal replaced"));
    assert.ok(isRecoverable(thread.getState(), "Pressure is fine"));
    assert.equal(thread.getState().total, 60);
    assert.equal(badge(), 60);
    assert.equal(thread.getState().sending, false);
  }
});
