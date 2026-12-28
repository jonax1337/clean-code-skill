import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';

import { ReceiptSync } from '../src/receipt-sync.js';
import { StockStore } from '../src/stock-store.js';
import { FakeDepot, FakeLogger, FakePrinter, MemoryStorage } from './support/fakes.js';

let depot, logger, printer, store, sync;

beforeEach(async () => {
  depot = new FakeDepot();
  logger = new FakeLogger();
  printer = new FakePrinter();
  store = new StockStore(new MemoryStorage());
  await store.open();
  sync = new ReceiptSync({ depot, store, printer, logger });
});

test('books every new receipt and returns how many there were', async () => {
  depot.deliver(7, ['fern', 4]);
  depot.deliver(9, ['fern', 2], ['pot-20', 1]);

  assert.equal(await sync.run(), 2);
  assert.deepEqual(store.levels(), { fern: 6, 'pot-20': 1 });
  assert.equal(store.lastReceipt, 9);
});

test('books nothing when nothing is new', async () => {
  depot.deliver(7, ['fern', 4]);
  await sync.run();

  assert.equal(await sync.run(), 0);
  assert.deepEqual(store.levels(), { fern: 4 });
});

test('a jammed printer does not stop the run', async () => {
  depot.deliver(7, ['fern', 4]);
  printer.jammed = true;

  assert.equal(await sync.run(), 1);
  assert.deepEqual(logger.lines, ['no label for fern of receipt 7: label printer answered 503']);
});
