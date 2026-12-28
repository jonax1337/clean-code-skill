import assert from "node:assert/strict";
import { test } from "node:test";
import type { Task } from "../src/task.ts";
import { crew, task } from "./support.ts";

const tasks: Task[] = [
  task(1, { title: "Rig the truss", area: "lighting", priority: "high", due: "2026-03-04", assignee: "Mara", done: true }),
  task(2, { title: "Paint the backdrop", due: "2026-03-12", assignee: "Tomasz" }),
  task(3, { title: "Buy tape", priority: "low" }),
  task(10, { title: "Focus the cues", area: "lighting", due: "2026-03-16", assignee: "Mara" }),
];

function listedIds(args: string[]): number[] {
  const { code, out } = crew(["list", "--json", ...args], tasks);
  assert.equal(code, 0);
  return JSON.parse(out).map((listed: Task) => listed.id);
}

test("lists the tasks in file order with aligned columns", () => {
  const { code, out } = crew(["list"], tasks);
  assert.equal(code, 0);
  assert.equal(
    out,
    [
      " 1  high    2026-03-04  lighting  Rig the truss (Mara)",
      " 2  normal  2026-03-12  set       Paint the backdrop (Tomasz)",
      " 3  low     -           set       Buy tape",
      "10  normal  2026-03-16  lighting  Focus the cues (Mara)",
      "",
    ].join("\n"),
  );
});

test("--json prints the tasks as they are in the file", () => {
  const { out } = crew(["list", "--json"], tasks);
  assert.deepEqual(JSON.parse(out), tasks);
});

test("filters can be combined", () => {
  assert.deepEqual(listedIds(["--area", "lighting"]), [1, 10]);
  assert.deepEqual(listedIds(["--open"]), [2, 3, 10]);
  assert.deepEqual(listedIds(["--area", "lighting", "--open"]), [10]);
});

test("--due-before leaves out the date itself and tasks without a due date", () => {
  assert.deepEqual(listedIds(["--due-before", "2026-03-16"]), [1, 2]);
});

test("--sort orders the tasks and keeps the file order for ties", () => {
  const unsorted = [
    task(1, { title: "Wax", priority: "low", due: "2026-03-09" }),
    task(2, { title: "apron", priority: "normal" }),
    task(3, { title: "Apron", priority: "high", due: "2026-03-09" }),
    task(4, { title: "Mast", priority: "normal", due: "2026-03-02" }),
  ];
  const sortedIds = (key: string) =>
    JSON.parse(crew(["list", "--json", "--sort", key], unsorted).out).map((listed: Task) => listed.id);

  assert.deepEqual(sortedIds("due"), [4, 1, 3, 2]);
  assert.deepEqual(sortedIds("priority"), [3, 2, 4, 1]);
  assert.deepEqual(sortedIds("title"), [2, 3, 4, 1]);
});

test("--sort applies to the filtered tasks and inside groups", () => {
  assert.deepEqual(listedIds(["--open", "--sort", "title"]), [3, 10, 2]);

  const { out } = crew(["list", "--sort", "title", "--group-by", "area"], tasks);
  assert.deepEqual(out.match(/^\w+:$|^ *\d+/gm), ["lighting:", "10", " 1", "set:", "3", "2"]);
});

test("--group-by area prints the areas in their fixed order", () => {
  const { out } = crew(["list", "--open", "--group-by", "area"], tasks);
  assert.equal(
    out,
    [
      "lighting:",
      "10  normal  2026-03-16  lighting  Focus the cues (Mara)",
      "",
      "set:",
      "2  normal  2026-03-12  set       Paint the backdrop (Tomasz)",
      "3  low     -           set       Buy tape",
      "",
    ].join("\n"),
  );
});

test("--group-by assignee prints unassigned tasks last", () => {
  const { out } = crew(["list", "--group-by", "assignee"], tasks);
  assert.deepEqual(out.match(/^\w+:$/gm), ["Mara:", "Tomasz:", "unassigned:"]);
});

test("a value that an option does not accept is a usage error", () => {
  assert.deepEqual(crew(["list", "--area", "catering"], tasks), {
    code: 2,
    out: "",
    err: 'crew: --area does not accept "catering", expected one of: lighting, sound, set, props\n',
  });
  assert.deepEqual(crew(["list", "--sort", "area"], tasks), {
    code: 2,
    out: "",
    err: 'crew: --sort does not accept "area", expected one of: due, priority, title\n',
  });
  assert.deepEqual(crew(["list", "--due-before", "2026-02-30"], tasks), {
    code: 2,
    out: "",
    err: 'crew: --due-before does not accept "2026-02-30", expected a date as YYYY-MM-DD\n',
  });
});
