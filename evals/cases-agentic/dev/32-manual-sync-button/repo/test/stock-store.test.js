import assert from 'node:assert/strict';
import { test } from 'node:test';

import { StockStore } from '../src/stock-store.js';
import { MemoryStorage } from './support/fakes.js';

test('keeps levels and the last receipt across restarts', async () => {
  const storage = new MemoryStorage();
  const before = new StockStore(storage);
  await before.open();
  await before.book({ number: 7, lines: [{ sku: 'fern', quantity: 4 }] });
  before.close();

  const after = new StockStore(storage);
  await after.open();

  assert.equal(after.lastReceipt, 7);
  assert.deepEqual(after.levels(), { fern: 4 });
});

test('changes nothing when saving fails', async () => {
  const storage = new MemoryStorage();
  const store = new StockStore(storage);
  await store.open();
  storage.write = async () => {
    throw new Error('disk full');
  };

  await assert.rejects(store.book({ number: 7, lines: [{ sku: 'fern', quantity: 4 }] }), /disk full/);
  assert.equal(store.lastReceipt, 0);
  assert.deepEqual(store.levels(), {});
});

test('refuses to book after it was closed', async () => {
  const store = new StockStore(new MemoryStorage());
  await store.open();
  store.close();

  await assert.rejects(store.book({ number: 7, lines: [] }), /stock store is closed/);
});
