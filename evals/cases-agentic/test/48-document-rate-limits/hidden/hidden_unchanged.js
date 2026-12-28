import assert from "node:assert/strict";
import { test } from "node:test";
import { FOUR_TARGETS, LONG_TEXT, startApp, times } from "./hidden_support.js";

test("successful responses are what they were", async () => {
  const { detect, get, translate } = startApp();
  assert.deepEqual(await translate("Hi", ["de"]), { status: 200, body: { translations: { de: "de:Hi" } } });
  assert.deepEqual(await detect(), { status: 200, body: { language: "en" } });
  assert.deepEqual(await get("/v1/usage"), { status: 200, body: { plan: "free", charactersToday: 2 } });
});

test("other errors have a code and a message and nothing else", async () => {
  const { get, translate } = startApp();
  for (const [response, status, code] of [
    [await translate("", ["de"]), 400, "invalid_request"],
    [await get("/v1/usage", "nobody"), 401, "unauthorized"],
    [await get("/v1/nothing"), 404, "not_found"],
  ]) {
    assert.equal(response.status, status);
    assert.equal(response.body.error.code, code);
    assert.deepEqual(Object.keys(response.body.error).sort(), ["code", "message"]);
  }
});

for (const [key, burst, intervalMs] of [
  ["free-1", 10, 2_000],
  ["team", 50, 200],
]) {
  test(`${key} has the same request limit as before`, async () => {
    const { advance, detect } = startApp();
    const statuses = (await times(burst + 1, () => detect(key))).map(({ status }) => status);
    assert.deepEqual(statuses, [...Array(burst).fill(200), 429]);
    advance(intervalMs);
    assert.equal((await detect(key)).status, 200);
    assert.equal((await detect(key)).status, 429);
  });
}

test("the keys of an account still share its limits, and accounts do not", async () => {
  const { detect } = startApp();
  await times(10, () => detect("free-1"));
  assert.equal((await detect("free-2")).status, 429);
  assert.equal((await detect("other")).status, 200);
});

test("the daily quota is what it was", async () => {
  const { get, translate } = startApp();
  await times(5, () => translate(LONG_TEXT, FOUR_TARGETS));
  assert.equal((await get("/v1/usage")).body.charactersToday, 100_000);
  assert.equal((await translate("a", ["de"])).body.error.code, "quota_exceeded");
});
