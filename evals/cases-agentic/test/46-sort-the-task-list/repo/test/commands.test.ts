import assert from "node:assert/strict";
import { test } from "node:test";
import { crew, task } from "./support.ts";

test("next picks the earliest due date, then the higher priority", () => {
  const tasks = [
    task(1, { priority: "high" }),
    task(2, { due: "2026-03-01", done: true }),
    task(3, { due: "2026-03-09", priority: "low" }),
    task(4, { due: "2026-03-09", priority: "high" }),
  ];
  assert.match(crew(["next"], tasks).out, /^Task 4: /);
});

test("next says so when everything is done", () => {
  assert.equal(crew(["next"], [task(1, { done: true })]).out, "Nothing left to do.\n");
});

test("show prints every field", () => {
  const { out } = crew(["show", "7"], [task(7, { title: "Buy tape", area: "props", due: "2026-03-09" })]);
  assert.equal(
    out,
    [
      "Task 7: Buy tape",
      "Area:     props",
      "Priority: normal",
      "Due:      2026-03-09",
      "Assignee: -",
      "Status:   open",
      "",
    ].join("\n"),
  );
});

test("show fails for a task that does not exist", () => {
  assert.deepEqual(crew(["show", "8"], [task(7)]), { code: 1, out: "", err: "crew: there is no task 8\n" });
  assert.equal(crew(["show", "seven"], [task(7)]).code, 2);
});

test("summary counts by crew member, ignoring the case of names when ordering", () => {
  const tasks = [
    task(1),
    task(2, { assignee: "Tomasz" }),
    task(3, { assignee: "ines", done: true }),
    task(4, { assignee: "Tomasz", done: true }),
  ];
  assert.equal(
    crew(["summary"], tasks).out,
    "ines: 0 open, 1 done\nTomasz: 1 open, 1 done\nunassigned: 1 open, 0 done\n",
  );
});
