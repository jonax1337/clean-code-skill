import assert from 'node:assert/strict';
import { test } from 'node:test';

import { settle, startApp } from './support/fakes.js';

const FIFTEEN_MINUTES = 15 * 60_000;

test('syncs every 15 minutes, counted from the end of the previous run', async () => {
  const { depot, timers } = await startApp();
  assert.deepEqual(timers.delays, [FIFTEEN_MINUTES]);

  depot.hold();
  await timers.fire();
  assert.deepEqual(timers.delays, []);

  depot.release();
  await settle();
  assert.deepEqual(timers.delays, [FIFTEEN_MINUTES]);
});

test('books only what is new since the previous run', async () => {
  const { depot, printer, timers, get } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  await timers.fire();
  depot.deliver(1042, ['pot-20', 5]);
  await timers.fire();

  assert.deepEqual((await get('/stock')).body.levels, { 'pot-20': 17 });
  assert.deepEqual(printer.labels, [
    { sku: 'pot-20', quantity: 12, receipt: 1041 },
    { sku: 'pot-20', quantity: 5, receipt: 1042 },
  ]);
});

test('reports a failed run and carries on with the next one', async () => {
  const { depot, timers, get } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  depot.down = true;
  await timers.fire();

  const { lastRun } = (await get('/sync')).body;
  assert.equal(lastRun.outcome, 'failed');
  assert.equal(lastRun.error, 'depot is unreachable');

  depot.down = false;
  await timers.fire();
  assert.deepEqual((await get('/stock')).body.levels, { 'pot-20': 12 });
});

test('pages on-call after three failed runs in a row, once', async () => {
  const { depot, pager, timers } = await startApp();
  depot.down = true;
  await timers.fire();
  await timers.fire();
  assert.deepEqual(pager.messages, []);

  await timers.fire();
  await timers.fire();
  assert.deepEqual(pager.messages, ['receipt sync failed 3 times in a row: depot is unreachable']);
});

test('a successful run resets the count of failures', async () => {
  const { depot, pager, timers } = await startApp();
  for (const down of [true, true, false, true, true]) {
    depot.down = down;
    await timers.fire();
  }

  assert.deepEqual(pager.messages, []);
});

test('closing waits for the run in progress and plans no other', async () => {
  const { app, depot, printer, storage, timers } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  depot.hold();
  await timers.fire();

  let closed = false;
  const closing = app.close().then(() => {
    closed = true;
  });
  await settle();
  assert.equal(closed, false);

  depot.release();
  await closing;
  assert.deepEqual(JSON.parse(storage.text), { lastReceipt: 1041, levels: { 'pot-20': 12 } });
  assert.equal(printer.labels.length, 1);
  assert.deepEqual(timers.delays, []);
});

test('a manual sync during a scheduled run waits for that run', async () => {
  const { app, depot, printer, timers } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  depot.hold();
  await timers.fire();
  const answer = app.handle({ method: 'POST', path: '/sync' });
  await settle();
  depot.release();

  assert.equal((await answer).body.lastRun.receipts, 1);
  assert.equal(depot.reads, 1);
  assert.equal(printer.labels.length, 1);
});

test('a scheduled run that comes due during a manual sync joins it, and the schedule goes on', async () => {
  const { app, depot, printer, timers } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  depot.hold();
  const answer = app.handle({ method: 'POST', path: '/sync' });
  await timers.fire();
  depot.release();
  await answer;
  await settle();

  assert.equal(depot.reads, 1);
  assert.equal(printer.labels.length, 1);
  assert.deepEqual(timers.delays, [FIFTEEN_MINUTES]);
});

test('closing waits for a manual sync in progress', async () => {
  const { app, depot, printer, storage } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  depot.hold();
  const answer = app.handle({ method: 'POST', path: '/sync' });
  await settle();
  const closing = app.close();
  await settle();
  depot.release();
  await closing;

  assert.equal((await answer).status, 200);
  assert.deepEqual(JSON.parse(storage.text), { lastReceipt: 1041, levels: { 'pot-20': 12 } });
  assert.equal(printer.labels.length, 1);
});
