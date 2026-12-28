import assert from "node:assert/strict";
import { test } from "node:test";
import type { Store } from "../src/store.ts";
import { openSession, run, titles } from "./hidden_support.ts";

/** Where the cursor goes after an undo is open; that it names an existing segment or nothing is not. */
function assertCursorIsValid(store: Store): void {
  const { segments, selectedId } = store.getState();
  assert.ok(
    selectedId === null || segments.some(({ id }) => id === selectedId),
    `selectedId ${selectedId} is not in the running order`,
  );
}

test("undoing an add does not leave the cursor on the segment that is gone", () => {
  const { store, session } = openSession();
  run(session, "select 2", "add music 3:00 Wrong Song", "undo");
  assertCursorIsValid(store);
});

test("a segment added after undoing an add does not land at the top", () => {
  const { store, session } = openSession();
  run(session, "add music 3:00 Wrong Song", "undo", "add music 3:10 Right Song");
  assert.equal(titles(store).at(-1), "Right Song");
});

test("the cursor stays valid when it moved between the change and the undo", () => {
  const { store, session } = openSession();
  run(session, "opener", "select 6", "undo");
  assertCursorIsValid(store);
  run(session, "select 3", "remove 3 4", "undo");
  assertCursorIsValid(store);
});
