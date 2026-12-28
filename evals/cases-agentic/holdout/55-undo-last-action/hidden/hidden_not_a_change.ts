import assert from "node:assert/strict";
import { test } from "node:test";
import { openSession, segments, SHOW } from "./hidden_support.ts";

for (const line of [
  "show",
  "help",
  "select 1",
  "move 1 up",
  "move 4 down",
  "rename 2 Copper Sky",
  "length 2 3:20",
  "remove 1 77",
  "rename 77 Nobody",
  "dance",
]) {
  test(`"${line}" is not a change, so undo takes back the one before it`, () => {
    const { store, session } = openSession();
    session.execute("length 3 4:00");
    const edited = segments(store);
    session.execute(line);
    assert.deepEqual(segments(store), edited);
    session.execute("undo");
    assert.deepEqual(segments(store), SHOW.segments);
  });
}
