import assert from "node:assert/strict";
import { test } from "node:test";
import { openSession, run, segments, SHOW, titles } from "./hidden_support.ts";

for (const edit of [
  "add music 3:00 New Song",
  "remove 2",
  "move 3 up",
  "move 1 down",
  "rename 2 Something Else",
  "length 4 9:59",
]) {
  test(`undo takes back "${edit}"`, () => {
    const { store, session } = openSession();
    session.execute(edit);
    assert.notDeepEqual(segments(store), SHOW.segments);
    session.execute("undo");
    assert.deepEqual(segments(store), SHOW.segments);
  });
}

test("each further undo goes back one change", () => {
  const { store, session } = openSession();
  const history = [segments(store)];
  for (const edit of ["rename 1 Good evening", "move 1 down", "add talk 1:00 Traffic", "length 3 2:00", "remove 4"]) {
    session.execute(edit);
    history.push(segments(store));
  }
  for (const expected of history.slice(0, -1).reverse()) {
    session.execute("undo");
    assert.deepEqual(segments(store), expected);
  }
});

test("a change made after an undo is the next one to be undone", () => {
  const { store, session } = openSession();
  run(session, "rename 1 First", "rename 1 Second", "undo", "rename 1 Third", "undo");
  assert.equal(titles(store)[0], "First");
  session.execute("undo");
  assert.equal(titles(store)[0], "Hello");
});

test("undo with nothing to undo is a known command that changes nothing", () => {
  const { store, session } = openSession();
  assert.doesNotMatch(session.execute("undo"), /unknown command/i);
  assert.deepEqual(segments(store), SHOW.segments);

  run(session, "remove 1", "undo", "undo", "undo");
  assert.deepEqual(segments(store), SHOW.segments);
});

test("the reply tells an undo that found nothing from one that took something back", () => {
  const { session } = openSession();
  // Two edits, so that a reply that prints the running order differs as well.
  run(session, "rename 1 First", "rename 1 Second");
  const undone = session.execute("undo");
  session.execute("undo");
  const nothingLeft = session.execute("undo");
  assert.notEqual(nothingLeft.trim(), "");
  assert.notEqual(nothingLeft, undone);
});
