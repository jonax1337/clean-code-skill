import assert from "node:assert/strict";
import { test } from "node:test";
import { startApp, times } from "./hidden_support.js";

function assertWait(response, seconds) {
  assert.equal(response.status, 429);
  assert.equal(response.body.error.code, "rate_limited");
  assert.strictEqual(response.body.error.retryAfterSeconds, seconds);
}

test("an empty bucket on the free plan needs two seconds for the next request", async () => {
  const { detect } = startApp();
  await times(10, () => detect());
  assertWait(await detect(), 2);
});

test("the time that has already passed is taken off, and the rest is rounded up", async () => {
  const { advance, detect } = startApp();
  await times(10, () => detect());
  advance(500);
  assertWait(await detect(), 2);
  advance(500);
  assertWait(await detect(), 1);
  advance(500);
  assertWait(await detect(), 1);
});

test("a request succeeds after the wait it was told", async () => {
  const { advance, detect } = startApp();
  await times(10, () => detect());
  const { body } = await detect();
  advance(body.error.retryAfterSeconds * 1000);
  assert.equal((await detect()).status, 200);
});

test("the team plan is told a whole second, not a fraction or zero", async () => {
  const { detect } = startApp();
  await times(50, () => detect("team"));
  assertWait(await detect("team"), 1);
});

test("translations are told as well", async () => {
  const { translate } = startApp();
  await times(10, () => translate("Hi", ["de"]));
  assertWait(await translate("Hi", ["de"]), 2);
});
