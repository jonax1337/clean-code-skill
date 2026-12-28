import assert from "node:assert/strict";
import { test } from "node:test";
import { canSend } from "../src/composer.ts";
import { isPending, openedThread } from "./hidden_support.ts";

test("the Send button works while an earlier comment is under way", async () => {
  const { send, thread } = await openedThread();
  await send("Seal replaced");
  thread.setDraft("Pressure is fine");
  assert.equal(canSend(thread.getState()), true);
  thread.setDraft(" ");
  assert.equal(canSend(thread.getState()), false);
});

test("two comments under way are confirmed one by one, in any order", async () => {
  for (const firstAnswered of [0, 1]) {
    const { badge, bodies, send, server, thread } = await openedThread();
    const posts = [await send("Seal replaced"), await send("Pressure is fine")];
    assert.deepEqual(bodies().slice(2).toSorted(), ["Pressure is fine", "Seal replaced"]);

    await posts[firstAnswered]?.accept();
    assert.deepEqual(bodies().slice(2).toSorted(), ["Pressure is fine", "Seal replaced"]);
    assert.equal(
      thread.getState().comments.filter(isPending).length,
      posts.filter((post) => !post.answered).length,
      "a comment is pending until its own answer has arrived",
    );
    assert.equal(thread.getState().sending, true, "a send is still waiting for its answer");

    await posts[1 - firstAnswered]?.accept();
    assert.deepEqual(bodies().slice(2).toSorted(), ["Pressure is fine", "Seal replaced"]);
    assert.equal(thread.getState().comments.some(isPending), false);
    assert.equal(thread.getState().sending, false);
    assert.equal(thread.getState().total, 62);
    assert.equal(badge(), 62);
    assert.equal(server.stored.length, 4);
    assert.notEqual(posts[0]?.input?.clientKey, posts[1]?.input?.clientKey);
  }
});

test("the same text sent twice in a row makes two comments", async () => {
  const { bodies, send, server } = await openedThread();
  const first = await send("Done");
  const second = await send("Done");
  await first.accept();
  await second.accept();
  assert.equal(server.stored.length, 4);
  assert.deepEqual(bodies().slice(2), ["Done", "Done"]);
});

test("a confirmation leaves the text typed in the meantime alone", async () => {
  const { reopen, send, thread } = await openedThread();
  const post = await send("Seal replaced");
  thread.setDraft("Pressure is");
  await post.accept();
  assert.equal(thread.getState().draft, "Pressure is");
  assert.equal(reopen().getState().draft, "Pressure is");
});
