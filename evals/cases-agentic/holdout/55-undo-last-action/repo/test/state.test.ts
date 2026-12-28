import assert from "node:assert/strict";
import { test } from "node:test";
import { initialState } from "../src/show-file.ts";
import { reduce } from "../src/state.ts";
import { SHOW } from "./support.ts";

const state = initialState(SHOW);

test("a new segment gets the next id and the selection", () => {
  const draft = { kind: "music", seconds: 100, title: "Tin Roof" } as const;
  const added = reduce(state, { type: "segment_added", draft, index: 0 });
  assert.deepEqual(added.segments[0], { id: 4, ...draft });
  assert.equal(added.nextId, 5);
  assert.equal(added.selectedId, 4);
});

test("removing the selected segment selects the one that takes its place", () => {
  const selected = reduce(state, { type: "segment_selected", id: 2 });
  const removed = reduce(selected, { type: "segment_removed", id: 2 });
  assert.equal(removed.selectedId, 3);
  assert.equal(reduce(removed, { type: "segment_removed", id: 3 }).selectedId, 1);
});

test("removing the last remaining segment leaves nothing selected", () => {
  const single = initialState({ ...SHOW, segments: SHOW.segments.slice(0, 1) });
  const selected = reduce(single, { type: "segment_selected", id: 1 });
  assert.equal(reduce(selected, { type: "segment_removed", id: 1 }).selectedId, null);
});

test("an action that changes nothing returns the same state", () => {
  assert.equal(reduce(state, { type: "segment_moved", id: 1, by: -1 }), state);
  assert.equal(reduce(state, { type: "segment_changed", id: 1, changes: { title: "Hello" } }), state);
  assert.equal(reduce(state, { type: "segment_removed", id: 99 }), state);
});
