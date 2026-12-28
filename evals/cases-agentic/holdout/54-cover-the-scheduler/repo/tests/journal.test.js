import assert from "node:assert/strict";
import { test } from "node:test";
import { formatEvent } from "../src/journal.js";

const at = Date.UTC(2026, 4, 4, 6, 30);

test("formatEvent names the job and what happened", () => {
  assert.equal(formatEvent({ type: "started", job: "herbs", at }), "2026-05-04T06:30:00Z herbs started");
});

test("formatEvent explains a failure and what comes next", () => {
  const failed = { type: "failed", job: "herbs", at, error: new Error("board answered 409") };
  assert.equal(
    formatEvent({ ...failed, retryAt: at + 30_000 }),
    "2026-05-04T06:30:00Z herbs failed: board answered 409 (retry at 2026-05-04T06:30:30Z)",
  );
  assert.equal(
    formatEvent({ ...failed, retryAt: null }),
    "2026-05-04T06:30:00Z herbs failed: board answered 409 (no retry)",
  );
});
