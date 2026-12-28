import assert from 'node:assert/strict';
import { test } from 'node:test';

import { settle, startApp } from './hidden_support.js';

test('a scheduled run that comes due during a manual one does not work on the same receipts', async () => {
  const { depot, timers, press, levels, labelledReceipts } = await startApp();
  depot.deliver(1, 'fern', 4);
  depot.deliver(2, 'fern', 3);
  depot.hold();
  const pressed = press();
  await settle();
  assert.equal(depot.readers, 1, 'the press did not start a run');
  await timers.fire();
  depot.release();
  await pressed;
  await settle();

  assert.equal(depot.mostReaders, 1);
  assert.deepEqual(await levels(), { fern: 7 });
  assert.deepEqual(labelledReceipts(), [1, 2]);
});
