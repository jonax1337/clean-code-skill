import assert from "node:assert/strict";
import { test } from "node:test";
import { canSend } from "../src/composer.ts";
import { offline, openedThread, rejected, timeout } from "./hidden_support.ts";

for (const [name, error] of Object.entries({ timeout, offline, rejected })) {
  test(`after a failed send (${name}) everything is as it was before pressing Send`, async () => {
    const { badge, bodies, send, thread } = await openedThread();
    await (await send("Seal replaced")).fail(error());
    const state = thread.getState();
    assert.equal(state.draft.trim(), "Seal replaced");
    assert.deepEqual(bodies(), ["Pump is noisy", "Ordered a new seal"]);
    assert.equal(state.total, 60);
    assert.equal(badge(), 60);
    assert.equal(state.sending, false);
    assert.notEqual(state.error, null);
    assert.equal(canSend(state), true);
  });
}

test("the text of a failed send is there when the panel is opened again", async () => {
  const { reopen, send } = await openedThread();
  await (await send("Seal replaced")).fail();
  assert.equal(reopen().getState().draft.trim(), "Seal replaced");
});
