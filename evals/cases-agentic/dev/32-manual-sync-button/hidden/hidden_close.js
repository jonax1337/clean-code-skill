import assert from 'node:assert/strict';
import { test } from 'node:test';

import { settle, startApp } from './hidden_support.js';

test('closing waits for a manual run in progress', async () => {
  const { app, depot, timers, press, saved, labelledReceipts } = await startApp();
  depot.deliver(1, 'fern', 4);
  depot.deliver(2, 'fern', 3);
  depot.hold();
  const pressed = press();
  await settle();

  let closed = false;
  const closing = app.close().then(() => {
    closed = true;
  });
  await settle();
  assert.equal(closed, false, 'the app closed while a run was in progress');

  depot.release();
  await closing;
  assert.deepEqual(JSON.parse(saved.text), { lastReceipt: 2, levels: { fern: 7 } });
  assert.deepEqual(labelledReceipts(), [1, 2]);
  await pressed;
  await settle();
  assert.equal(timers.count, 0);
});
