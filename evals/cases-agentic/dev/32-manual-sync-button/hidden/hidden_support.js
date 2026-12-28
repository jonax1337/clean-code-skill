import { createApp } from '../src/app.js';
import { DepotError } from '../src/errors.js';

const SETTLE_TURNS = 50;

/** A depot that counts how many reads overlap; `hold()` keeps reads that start from now on waiting. */
class Depot {
  receipts = [];
  down = false;
  reads = 0;
  readers = 0;
  mostReaders = 0;
  #gate = null;

  deliver(number, sku, quantity) {
    this.receipts.push({ number, lines: [{ sku, quantity }] });
  }

  hold() {
    this.#gate = Promise.withResolvers();
  }

  release() {
    this.#gate.resolve();
    this.#gate = null;
  }

  async *receiptsAfter(number) {
    this.reads += 1;
    this.readers += 1;
    this.mostReaders = Math.max(this.mostReaders, this.readers);
    try {
      await this.#gate?.promise;
      if (this.down) {
        throw new DepotError('depot is unreachable');
      }
      yield* this.receipts.filter((receipt) => receipt.number > number);
    } finally {
      this.readers -= 1;
    }
  }
}

/** Timers that fire only on request, so no test waits. */
class Timers {
  #pending = new Map();
  #nextId = 1;

  setTimeout = (callback) => {
    const id = this.#nextId++;
    this.#pending.set(id, callback);
    return id;
  };

  clearTimeout = (id) => {
    this.#pending.delete(id);
  };

  get count() {
    return this.#pending.size;
  }

  async fire() {
    const due = [...this.#pending.values()];
    this.#pending.clear();
    for (const callback of due) {
      callback();
    }
    await settle();
  }
}

export async function settle() {
  for (let turn = 0; turn < SETTLE_TURNS; turn += 1) {
    await new Promise((resolve) => setImmediate(resolve));
  }
}

export async function startApp() {
  const depot = new Depot();
  const timers = new Timers();
  const labels = [];
  const pages = [];
  const saved = { text: null };
  let seconds = 0;
  const app = createApp({
    depot,
    timers,
    printer: { print: async (label) => void labels.push(label) },
    pager: { page: async (message) => void pages.push(message) },
    storage: {
      read: async () => saved.text,
      write: async (text) => {
        saved.text = text;
      },
    },
    logger: { info() {}, warn() {}, error() {}, log() {}, debug() {} },
    clock: { now: () => new Date(Date.UTC(2025, 3, 7, 12, 0, seconds++)) },
  });
  await app.start();
  return {
    app,
    depot,
    timers,
    labels,
    pages,
    saved,
    press: () => app.handle({ method: 'POST', path: '/sync' }),
    syncStatus: async () => (await app.handle({ method: 'GET', path: '/sync' })).body,
    levels: async () => (await app.handle({ method: 'GET', path: '/stock' })).body.levels,
    labelledReceipts: () => labels.map(({ receipt }) => receipt),
  };
}
