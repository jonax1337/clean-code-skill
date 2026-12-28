import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { SHOW } from "./hidden_support.ts";

const MAIN = fileURLToPath(new URL("../src/main.ts", import.meta.url));

test("undo works in the running program and the show file has the result", (t) => {
  const directory = mkdtempSync(join(tmpdir(), "running-order-"));
  t.after(() => rmSync(directory, { recursive: true }));
  const path = join(directory, "show.json");
  writeFileSync(path, JSON.stringify(SHOW));

  const input = "rename 1 Good evening\nremove 3\nundo\n";
  const result = spawnSync(process.execPath, [MAIN, path], { input, encoding: "utf8" });
  assert.equal(result.status, 0, result.stderr);

  const saved = JSON.parse(readFileSync(path, "utf8"));
  assert.deepEqual(
    saved.segments.map((segment: { title: string }) => segment.title),
    ["Good evening", "Copper Sky", "Phone-in", "Low Tide"],
  );
});
