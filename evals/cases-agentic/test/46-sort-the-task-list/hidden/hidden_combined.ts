import assert from "node:assert/strict";
import { test } from "node:test";
import { listed, listedAsJson, TASKS } from "./support.ts";

test("filters and sorting combine", () => {
  assert.deepEqual(listed("--open", "--sort", "due"), [5, 3, 4, 2, 11, 7]);
  assert.deepEqual(listed("--sort", "title", "--area", "props"), [7, 11, 3]);
  assert.deepEqual(listed("--due-before", "2026-04-10", "--sort", "priority"), [5, 8, 9, 3]);
});

test("--json prints the whole tasks in sorted order", () => {
  const byId = (id: number) => TASKS.find((task) => task.id === id);
  assert.deepEqual(listedAsJson("--sort", "due"), [5, 3, 8, 9, 4, 2, 11, 7].map(byId));
  assert.deepEqual(listedAsJson("--open", "--sort", "priority"), [2, 5, 4, 7, 11, 3].map(byId));
});

test("areas keep their order and are sorted inside", () => {
  assert.deepEqual(listed("--group-by", "area", "--sort", "due"), [
    "lighting:", 8, 2, "sound:", 4, "set:", 5, 9, "props:", 3, 11, 7,
  ]);
});

test("crew members keep their order and are sorted inside", () => {
  assert.deepEqual(listed("--sort", "priority", "--group-by", "assignee"), [
    "Ines:", 5, 4, 8, "Tomasz:", 2, 11, 3, "unassigned:", 7, 9,
  ]);
});
