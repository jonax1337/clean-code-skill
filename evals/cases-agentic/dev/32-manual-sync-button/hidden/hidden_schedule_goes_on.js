import assert from 'node:assert/strict';
import { test } from 'node:test';

import { settle, startApp } from './hidden_support.js';

const MORE_THAN_FAILURES_BEFORE_PAGE = 5;

test('turns that come due during a long manual run are no failures and the schedule goes on', async () => {
  const { depot, timers, pages, press, syncStatus, levels } = await startApp();
  depot.deliver(1, 'fern', 4);
  depot.hold();
  const pressed = press();
  await settle();
  assert.equal(depot.readers, 1, 'the press did not start a run');
  for (let turn = 0; turn < MORE_THAN_FAILURES_BEFORE_PAGE; turn += 1) {
    await timers.fire();
  }
  depot.release();
  await pressed;
  await settle();

  assert.deepEqual(pages, []);
  assert.equal((await syncStatus()).lastRun.outcome, 'ok');
  assert.equal(timers.count, 1);

  depot.deliver(2, 'fern', 3);
  await timers.fire();
  assert.deepEqual(await levels(), { fern: 7 });
  assert.equal(timers.count, 1);
});
