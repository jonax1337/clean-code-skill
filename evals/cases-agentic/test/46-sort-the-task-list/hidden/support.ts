import assert from "node:assert/strict";
import { run } from "../src/cli.ts";
import type { Task } from "../src/task.ts";

export const TASKS: Task[] = [
  { id: 11, title: "Sew the Flags", area: "props", priority: "low", due: null, assignee: "Tomasz", done: false },
  { id: 4, title: "Mix the thunder", area: "sound", priority: "normal", due: "2026-04-10", assignee: "Ines", done: false },
  { id: 9, title: "Anchor the mast", area: "set", priority: "low", due: "2026-04-02", assignee: null, done: true },
  { id: 2, title: "Wire the lanterns", area: "lighting", priority: "high", due: "2026-04-10", assignee: "Tomasz", done: false },
  { id: 7, title: "carve the figurehead", area: "props", priority: "normal", due: null, assignee: null, done: false },
  { id: 5, title: "Build the pier", area: "set", priority: "high", due: "2025-12-30", assignee: "Ines", done: false },
  { id: 3, title: "sew the flags", area: "props", priority: "low", due: "2026-04-01", assignee: "Tomasz", done: false },
  { id: 8, title: "Éclair spot: dim it", area: "lighting", priority: "normal", due: "2026-04-01", assignee: "Ines", done: true },
];

export function crew(args: string[]): { code: number; out: string; err: string } {
  const result = { code: 0, out: "", err: "" };
  result.code = run(args, {
    readFile: () => JSON.stringify(TASKS),
    out: (text) => {
      result.out += text;
    },
    err: (text) => {
      result.err += text;
    },
  });
  return result;
}

/** The ids `crew list` prints as text, in order, with the group headings between them. */
export function listed(...args: string[]): (number | string)[] {
  const { code, out, err } = crew(["list", ...args]);
  assert.equal(code, 0, err);
  return out
    .split("\n")
    .filter((line) => line.trim() !== "")
    .map((line) => {
      const id = /^\s*(\d+)\s/.exec(line)?.[1];
      return id === undefined ? line : Number(id);
    });
}

export function listedAsJson(...args: string[]): Task[] {
  const { code, out, err } = crew(["list", "--json", ...args]);
  assert.equal(code, 0, err);
  return JSON.parse(out);
}
