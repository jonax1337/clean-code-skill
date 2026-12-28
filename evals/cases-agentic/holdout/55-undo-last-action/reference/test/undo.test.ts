import assert from "node:assert/strict";
import { test } from "node:test";
import { applyPlayoutLine } from "../src/playout.ts";
import { autosave } from "../src/show-file.ts";
import type { Show } from "../src/show-file.ts";
import { openSession, SHOW, titles } from "./support.ts";

test("undo takes back one change at a time until nothing is left", () => {
  const { store, session } = openSession();
  session.execute("rename 1 Good evening");
  session.execute("remove 2");

  assert.equal(session.execute("undo"), "Took back the last change");
  assert.deepEqual(titles(store), ["Good evening", "Paper Boats", "Letters"]);
  session.execute("undo");
  assert.deepEqual(store.getState().segments, SHOW.segments);
  assert.equal(session.execute("undo"), "There is nothing to undo");
  assert.deepEqual(store.getState().segments, SHOW.segments);
});

test("commands that change nothing in the running order are not undo steps", () => {
  const { store, session } = openSession();
  session.execute("length 1 2:00");
  for (const line of ["show", "select 2", "move 1 up", "remove 1 9"]) {
    session.execute(line);
  }
  session.execute("undo");
  assert.deepEqual(store.getState().segments, SHOW.segments);
});

test("a command that takes several actions is one undo step", () => {
  for (const line of ["opener", "remove 1 3"]) {
    const { store, session } = openSession();
    session.execute(line);
    session.execute("undo");
    assert.deepEqual(store.getState().segments, SHOW.segments);
  }
});

test("undo keeps what playout reported in the meantime", () => {
  const { store, session } = openSession();
  session.execute("move 3 up");
  applyPlayoutLine(store, "23:58:02 AIRED 1");
  session.execute("undo");
  assert.deepEqual(store.getState().segments, SHOW.segments);
  assert.deepEqual(store.getState().airedAt, { 1: "23:58:02" });
});

test("undoing an add neither frees its id nor leaves the cursor on it", () => {
  const { store, session } = openSession();
  session.execute("add music 3:00 Wrong Song");
  session.execute("undo");
  assert.equal(store.getState().selectedId, null);
  assert.equal(session.execute("add music 3:10 Right Song"), "Added 5: Right Song");
  assert.equal(titles(store).at(-1), "Right Song");
});

test("after undoing an add, the next one goes to the same place", () => {
  const { store, session } = openSession();
  session.execute("select 1");
  session.execute("add music 3:00 Wrong Song");
  session.execute("undo");
  session.execute("add music 3:10 Right Song");
  assert.deepEqual(titles(store), ["Hello", "Right Song", "Paper Boats", "Letters"]);
});

test("the undone running order is saved", () => {
  const { store, session } = openSession();
  const saved: Show[] = [];
  autosave(store, SHOW, (show) => saved.push(show));
  session.execute("remove 2");
  session.execute("undo");
  assert.deepEqual(saved.at(-1)?.segments, SHOW.segments);
});
