import assert from 'node:assert/strict';
import { test } from 'node:test';

import { startApp } from './hidden_support.js';

test('a press books and labels what is new and answers like GET /sync', async () => {
  const { depot, press, syncStatus, levels, labelledReceipts } = await startApp();
  depot.deliver(1, 'fern', 4);
  depot.deliver(2, 'fern', 3);

  const { status, body } = await press();

  assert.ok(status >= 200 && status < 300, `status ${status}`);
  assert.equal(body.lastRun.outcome, 'ok');
  assert.equal(body.lastRun.receipts, 2);
  assert.deepEqual(body, await syncStatus());
  assert.deepEqual(await levels(), { fern: 7 });
  assert.deepEqual(labelledReceipts(), [1, 2]);
});

test('presses and scheduled runs that follow each other each book only what is new', async () => {
  const { depot, timers, press, syncStatus, levels, labelledReceipts } = await startApp();
  depot.deliver(1, 'fern', 4);
  await timers.fire();
  depot.deliver(2, 'fern', 3);
  assert.equal((await press()).body.lastRun.receipts, 1);
  assert.equal((await press()).body.lastRun.receipts, 0);
  depot.deliver(3, 'pot-20', 2);
  await timers.fire();

  assert.equal((await syncStatus()).lastRun.receipts, 1);
  assert.deepEqual(await levels(), { fern: 7, 'pot-20': 2 });
  assert.deepEqual(labelledReceipts(), [1, 2, 3]);
});
