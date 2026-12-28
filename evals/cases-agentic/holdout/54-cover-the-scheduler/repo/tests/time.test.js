import assert from "node:assert/strict";
import { test } from "node:test";
import { parseDuration, parseTimeOfDay } from "../src/time.js";

test("parseDuration understands seconds, minutes and hours", () => {
  assert.equal(parseDuration("40s"), 40_000);
  assert.equal(parseDuration("12m"), 720_000);
  assert.equal(parseDuration("6h"), 21_600_000);
});

test("parseDuration rejects anything else", () => {
  for (const text of ["", "0m", "12", "1.5h", "2d", "-3m", undefined]) {
    assert.equal(parseDuration(text), null, `${text}`);
  }
});

test("parseTimeOfDay returns hour and minute", () => {
  assert.deepEqual(parseTimeOfDay("06:30"), { hour: 6, minute: 30 });
  assert.deepEqual(parseTimeOfDay("23:59"), { hour: 23, minute: 59 });
});

test("parseTimeOfDay rejects anything else", () => {
  for (const text of ["6:30", "24:00", "12:60", "noon", ""]) {
    assert.equal(parseTimeOfDay(text), null, text);
  }
});
