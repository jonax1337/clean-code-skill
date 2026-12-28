import assert from "node:assert/strict";
import { test } from "node:test";
import { openSession, run } from "./hidden_support.ts";

test("the id of an undone segment is not given to the next one", () => {
  const { store, session } = openSession();
  session.execute("add music 3:00 Wrong Song");
  const undone = store.getState().segments.find(({ title }) => title === "Wrong Song")?.id;
  run(session, "undo", "add music 3:10 Right Song");
  const added = store.getState().segments.find(({ title }) => title === "Right Song")?.id;
  assert.notEqual(added, undefined);
  assert.notEqual(added, undone);
});

test("none of the ids of an undone opener come back", () => {
  const { store, session } = openSession();
  session.execute("opener");
  const used = new Set(store.getState().segments.map(({ id }) => id));
  run(session, "undo", "undo", "undo", "add talk 1:00 Fresh");
  const added = store.getState().segments.find(({ title }) => title === "Fresh")?.id;
  assert.ok(added !== undefined && !used.has(added), `id ${added} was used before`);
});
