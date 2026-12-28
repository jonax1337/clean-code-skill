import assert from "node:assert/strict";
import { test } from "node:test";
import { openSession, run, segments, SHOW, titles } from "./hidden_support.ts";

test("one undo takes back the whole hour opener", () => {
  const { store, session } = openSession();
  run(session, "opener", "undo");
  assert.deepEqual(segments(store), SHOW.segments);
});

test("one undo brings back everything a remove took out, in place", () => {
  const { store, session } = openSession();
  run(session, "remove 1 3 4", "undo");
  assert.deepEqual(segments(store), SHOW.segments);
});

test("the change before a command with several steps is undone separately", () => {
  const { store, session } = openSession();
  run(session, "rename 1 Good evening", "opener", "undo");
  assert.deepEqual(titles(store), ["Good evening", "Copper Sky", "Phone-in", "Low Tide"]);
  session.execute("undo");
  assert.deepEqual(segments(store), SHOW.segments);
});
