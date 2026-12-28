import assert from "node:assert/strict";
import { test } from "node:test";
import { applyPlayoutLine } from "../src/playout.ts";
import { autosave } from "../src/show-file.ts";
import type { Show } from "../src/show-file.ts";
import { openSession, SHOW } from "./support.ts";

test("edits and playout reports are saved, moving the cursor is not", () => {
  const { store, session } = openSession();
  const saved: Show[] = [];
  autosave(store, SHOW, (show) => saved.push(show));

  session.execute("select 2");
  assert.equal(saved.length, 0);

  session.execute("add jingle 0:10 Sting");
  applyPlayoutLine(store, "23:58:02 AIRED 1");
  assert.equal(saved.length, 2);
  assert.deepEqual(saved[1], {
    title: "Test Night",
    startsAt: "23:58",
    nextId: 5,
    segments: SHOW.segments.toSpliced(2, 0, { id: 4, kind: "jingle", seconds: 10, title: "Sting" }),
    airedAt: { 1: "23:58:02" },
  });
});
