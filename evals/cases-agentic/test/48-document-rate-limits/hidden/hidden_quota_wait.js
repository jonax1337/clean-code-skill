import assert from "node:assert/strict";
import { test } from "node:test";
import { FOUR_TARGETS, LONG_TEXT, startApp, times } from "./hidden_support.js";

async function useUpQuota(app) {
  const responses = await times(5, () => app.translate(LONG_TEXT, FOUR_TARGETS));
  assert.ok(responses.every(({ status }) => status === 200));
}

for (const [at, seconds] of [
  ["2025-06-03T00:00:00Z", 86_400],
  ["2025-06-03T09:00:00Z", 54_000],
  ["2025-06-03T20:15:00Z", 13_500],
  ["2025-06-03T23:59:58.400Z", 2],
]) {
  test(`at ${at} the quota is back in ${seconds} seconds`, async () => {
    const app = startApp(at);
    await useUpQuota(app);
    const response = await app.translate("Hello", ["de"]);
    assert.equal(response.status, 429);
    assert.equal(response.body.error.code, "quota_exceeded");
    assert.strictEqual(response.body.error.retryAfterSeconds, seconds);
    app.advance(seconds * 1000);
    assert.equal((await app.translate("Hello", ["de"])).status, 200);
  });
}
