import assert from "node:assert/strict";
import { test } from "node:test";
import { repeat, startApp } from "./support.js";

const LONG_TEXT = "a".repeat(5_000);
const FOUR_TARGETS = ["de", "fr", "it", "nl"];

test("rejects requests once the bucket is empty", async () => {
  const { detect } = startApp();
  const responses = await repeat(11, () => detect("Hello"));
  assert.deepEqual(new Set(responses.slice(0, 10).map(({ status }) => status)), new Set([200]));
  assert.equal(responses[10].status, 429);
  assert.equal(responses[10].body.error.code, "rate_limited");
});

test("admits another request after a refill", async () => {
  const { advance, detect } = startApp();
  await repeat(10, () => detect("Hello"));
  advance(2_000);
  assert.equal((await detect("Hello")).status, 200);
  assert.equal((await detect("Hello")).status, 429);
});

test("one account does not use up the requests of another", async () => {
  const { detect } = startApp();
  await repeat(11, () => detect("Hello"));
  assert.equal((await detect("Hello", "other")).status, 200);
});

test("counts the characters of a translation", async () => {
  const { get, translate } = startApp();
  await translate({ text: "Hello", targets: ["de", "fr"] });
  assert.deepEqual((await get("/v1/usage")).body, { plan: "free", charactersToday: 10 });
});

test("rejects a translation that does not fit into the quota", async () => {
  const { translate } = startApp();
  await repeat(5, () => translate({ text: LONG_TEXT, targets: FOUR_TARGETS }));
  const response = await translate({ text: "Hello", targets: ["de"] });
  assert.equal(response.status, 429);
  assert.equal(response.body.error.code, "quota_exceeded");
});

test("starts a new quota on the next day", async () => {
  const { advance, get, translate } = startApp({ at: "2025-03-10T23:59:00Z" });
  await translate({ text: "Hello", targets: ["de"] });
  advance(60_000);
  assert.equal((await get("/v1/usage")).body.charactersToday, 0);
});
