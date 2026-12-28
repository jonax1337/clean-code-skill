import assert from 'node:assert/strict';
import { test } from 'node:test';

import { settle, startApp } from './hidden_support.js';

test('a press during a scheduled run does not work on the same receipts', async () => {
  const { depot, timers, press, levels, labelledReceipts } = await startApp();
  depot.deliver(1, 'fern', 4);
  depot.deliver(2, 'fern', 3);
  depot.hold();
  await timers.fire();
  const pressed = press();
  await settle();
  depot.release();
  const { status } = await pressed;
  await settle();

  assert.notEqual(status, 500);
  assert.equal(depot.mostReaders, 1);
  assert.deepEqual(await levels(), { fern: 7 });
  assert.deepEqual(labelledReceipts(), [1, 2]);
});

test('presses at the same time do not work on the same receipts', async () => {
  const { depot, press, levels, labelledReceipts } = await startApp();
  depot.deliver(1, 'fern', 4);
  depot.deliver(2, 'fern', 3);
  depot.hold();
  const pressed = [press(), press(), press()];
  await settle();
  depot.release();
  const statuses = (await Promise.all(pressed)).map(({ status }) => status);
  await settle();

  assert.ok(!statuses.includes(500), `statuses ${statuses}`);
  assert.equal(depot.mostReaders, 1);
  assert.deepEqual(await levels(), { fern: 7 });
  assert.deepEqual(labelledReceipts(), [1, 2]);
});
