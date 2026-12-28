import assert from "node:assert/strict";
import { test } from "node:test";
import { readPlan } from "../src/config.js";
import { PlanError } from "../src/errors.js";

const herbs = { name: "herbs", valve: 4, every: "6h", water: "90s" };

function planErrorWith(text) {
  return (error) => error instanceof PlanError && error.message.includes(text);
}

test("readPlan fills in the defaults", () => {
  assert.deepEqual(readPlan({ beds: [herbs] }), {
    pumps: 1,
    beds: [{ name: "herbs", valve: 4, everyMs: 21_600_000, waterMs: 90_000, priority: 0, retries: 0 }],
  });
});

test("readPlan reads a daily bed", () => {
  const { beds } = readPlan({
    pumps: 2,
    beds: [{ name: "tomatoes", valve: 2, daily: "06:30", water: "12m", priority: 3, retries: 2 }],
  });
  assert.deepEqual(beds, [
    { name: "tomatoes", valve: 2, daily: { hour: 6, minute: 30 }, waterMs: 720_000, priority: 3, retries: 2 },
  ]);
});

test("readPlan wants either an interval or a time of day", () => {
  assert.throws(() => readPlan({ beds: [{ ...herbs, daily: "06:30" }] }), planErrorWith("herbs"));
  assert.throws(() => readPlan({ beds: [{ ...herbs, every: undefined }] }), planErrorWith("herbs"));
});

test("readPlan rejects values it cannot use", () => {
  assert.throws(() => readPlan({ beds: [{ ...herbs, every: "25h" }] }), planErrorWith("every"));
  assert.throws(() => readPlan({ beds: [{ ...herbs, water: "long" }] }), planErrorWith("water"));
  assert.throws(() => readPlan({ beds: [{ ...herbs, valve: undefined }] }), planErrorWith("valve"));
  assert.throws(() => readPlan({ beds: [{ ...herbs, retries: -1 }] }), planErrorWith("retries"));
  assert.throws(() => readPlan({ pumps: 0, beds: [] }), planErrorWith("pumps"));
});
