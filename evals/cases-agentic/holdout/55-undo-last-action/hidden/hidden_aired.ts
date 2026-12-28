import assert from "node:assert/strict";
import { test } from "node:test";
import { applyPlayoutLine } from "../src/playout.ts";
import { openSession, run, segments, SHOW } from "./hidden_support.ts";

test("undo takes back the edit and keeps a playout report that came after it", () => {
  const { store, session } = openSession();
  session.execute("move 4 up");
  applyPlayoutLine(store, "20:00:02 AIRED 1");
  session.execute("undo");
  assert.deepEqual(segments(store), SHOW.segments);
  assert.deepEqual({ ...store.getState().airedAt }, { 1: "20:00:02" });
});

test("reports between several edits all survive undoing them", () => {
  const { store, session } = openSession();
  applyPlayoutLine(store, "20:00:02 AIRED 1");
  session.execute("rename 3 Listeners call");
  applyPlayoutLine(store, "20:01:03 AIRED 2");
  session.execute("remove 4");
  applyPlayoutLine(store, "20:04:20 AIRED 3");
  run(session, "undo", "undo", "undo");
  assert.deepEqual(segments(store), SHOW.segments);
  assert.deepEqual({ ...store.getState().airedAt }, { 1: "20:00:02", 2: "20:01:03", 3: "20:04:20" });
});
