import assert from "node:assert/strict";
import { appendFileSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { applyPlayoutLine, openPlayoutLog } from "../src/playout.ts";
import { openSession } from "./support.ts";

test("an AIRED line records when the segment went out and other lines are ignored", () => {
  const { store } = openSession();
  applyPlayoutLine(store, "23:57:00 CARRIER OK");
  applyPlayoutLine(store, "23:58:02 AIRED 1");
  assert.deepEqual(store.getState().airedAt, { 1: "23:58:02" });
});

test("catching up applies new complete lines only", (t) => {
  const directory = mkdtempSync(join(tmpdir(), "playout-"));
  t.after(() => rmSync(directory, { recursive: true }));
  const path = join(directory, "playout.log");
  const { store } = openSession();
  const log = openPlayoutLog(path);

  log.catchUp(store);
  assert.deepEqual(store.getState().airedAt, {});

  appendFileSync(path, "23:58:02 AIRED 1\n23:59:0");
  log.catchUp(store);
  assert.deepEqual(store.getState().airedAt, { 1: "23:58:02" });

  appendFileSync(path, "3 AIRED 2\n");
  log.catchUp(store);
  assert.deepEqual(store.getState().airedAt, { 1: "23:58:02", 2: "23:59:03" });
});
