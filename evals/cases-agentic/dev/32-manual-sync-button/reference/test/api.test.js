import assert from 'node:assert/strict';
import { test } from 'node:test';

import { startApp } from './support/fakes.js';

test('lists all stock levels', async () => {
  const { depot, timers, get } = await startApp();
  depot.deliver(1041, ['pot-20', 12], ['soil-40l', 30]);
  await timers.fire();

  assert.deepEqual(await get('/stock'), {
    status: 200,
    body: { levels: { 'pot-20': 12, 'soil-40l': 30 } },
  });
});

test('answers one stock level', async () => {
  const { depot, timers, get } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  await timers.fire();

  assert.deepEqual(await get('/stock/pot-20'), { status: 200, body: { sku: 'pot-20', quantity: 12 } });
});

test('answers 404 for a product that was never received', async () => {
  const { get } = await startApp();

  assert.deepEqual(await get('/stock/fern'), { status: 404, body: { error: 'unknown product fern' } });
});

test('reports no last run before the first sync', async () => {
  const { get } = await startApp();

  assert.deepEqual(await get('/sync'), { status: 200, body: { intervalMinutes: 15, lastRun: null } });
});

test('reports the last run', async () => {
  const { depot, timers, get } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  depot.deliver(1042, ['fern', 6]);
  await timers.fire();

  const { body } = await get('/sync');

  assert.deepEqual(body.lastRun, {
    startedAt: '2025-04-07T12:00:00.000Z',
    finishedAt: '2025-04-07T12:00:00.000Z',
    outcome: 'ok',
    receipts: 2,
    error: null,
  });
});

test('answers 404 for an unknown path and 405 for an unsupported method', async () => {
  const { app } = await startApp();

  assert.equal((await app.handle({ method: 'GET', path: '/labels' })).status, 404);
  assert.equal((await app.handle({ method: 'DELETE', path: '/stock' })).status, 405);
});

test('POST /sync books new receipts and answers like GET /sync', async () => {
  const { app, depot, get } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);

  const answer = await app.handle({ method: 'POST', path: '/sync' });

  assert.equal(answer.status, 200);
  assert.equal(answer.body.lastRun.receipts, 1);
  assert.deepEqual(answer, await get('/sync'));
  assert.deepEqual((await get('/stock')).body.levels, { 'pot-20': 12 });
});

test('POST /sync answers 502 when the run fails, and the next one works', async () => {
  const { app, depot, get } = await startApp();
  depot.deliver(1041, ['pot-20', 12]);
  depot.down = true;

  assert.deepEqual(await app.handle({ method: 'POST', path: '/sync' }), {
    status: 502,
    body: { error: 'receipt sync failed: depot is unreachable' },
  });
  assert.equal((await get('/sync')).body.lastRun.outcome, 'failed');

  depot.down = false;
  assert.equal((await app.handle({ method: 'POST', path: '/sync' })).status, 200);
});
