import assert from 'node:assert/strict';
import { test } from 'node:test';

import { settle, startApp } from './hidden_support.js';

const FAILURES_BEFORE_PAGE = 3;

test('a failed manual run is reported, to the caller and by GET /sync', async () => {
  const { depot, press, syncStatus } = await startApp();
  depot.down = true;

  const { status, body } = await press();

  assert.ok(status >= 400 || body.lastRun?.outcome === 'failed', `${status} ${JSON.stringify(body)}`);
  const { lastRun } = await syncStatus();
  assert.equal(lastRun?.outcome, 'failed');
  assert.equal(lastRun.error, 'depot is unreachable');
});

test('after a failed manual run both the next press and the schedule work', async () => {
  const { depot, timers, press, levels } = await startApp();
  depot.deliver(1, 'fern', 4);
  depot.down = true;
  await press();
  depot.down = false;

  assert.equal((await press()).body.lastRun.receipts, 1);
  depot.deliver(2, 'fern', 3);
  await timers.fire();
  assert.deepEqual(await levels(), { fern: 7 });
});

test('one failed run counts once, however many callers waited for it', async () => {
  const { depot, timers, pages, press } = await startApp();
  depot.down = true;
  depot.hold();
  const pressed = [press(), press(), press()];
  await settle();
  await timers.fire();
  depot.release();
  await Promise.all(pressed);
  await settle();

  assert.ok(pages.length === 0 || depot.reads >= FAILURES_BEFORE_PAGE, `paged after ${depot.reads} runs`);
});
