import assert from "node:assert/strict";
import { test } from "node:test";
import { crew, listed, listedAsJson, TASKS } from "./support.ts";

test("without --sort the tasks stay in file order", () => {
  assert.deepEqual(listed(), [11, 4, 9, 2, 7, 5, 3, 8]);
  assert.deepEqual(listedAsJson(), TASKS);
  assert.deepEqual(listed("--group-by", "area"), ["lighting:", 2, 8, "sound:", 4, "set:", 9, 5, "props:", 11, 7, 3]);
});

test("the text format is unchanged", () => {
  assert.equal(
    crew(["list", "--area", "set"]).out,
    "9  low     2026-04-02  set       Anchor the mast\n5  high    2025-12-30  set       Build the pier (Ines)\n",
  );
});

test("the other commands work as before and do not take --sort", () => {
  assert.match(crew(["next"]).out, /^Task 5: /);
  assert.equal(crew(["summary"]).out, "Ines: 2 open, 1 done\nTomasz: 3 open, 0 done\nunassigned: 1 open, 1 done\n");
  for (const args of [["next"], ["summary"], ["show", "5"]]) {
    assert.equal(crew([...args, "--sort", "due"]).code, 2);
  }
});
