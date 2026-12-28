import { createApp } from '../../src/app.js';
import { DepotError } from '../../src/errors.js';

export const NOON = new Date('2025-04-07T12:00:00.000Z');

/** A depot with a list of receipts. `hold()` keeps reads waiting until `release()`. */
export class FakeDepot {
  receipts = [];
  down = false;
  reads = 0;
  #gate = null;

  deliver(number, ...lines) {
    this.receipts.push({ number, lines: lines.map(([sku, quantity]) => ({ sku, quantity })) });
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
    await this.#gate?.promise;
    if (this.down) {
      throw new DepotError('depot is unreachable');
    }
    yield* this.receipts.filter((receipt) => receipt.number > number);
  }
}

export class FakePrinter {
  labels = [];
  jammed = false;

  async print(label) {
    if (this.jammed) {
      throw new Error('label printer answered 503');
    }
    this.labels.push(label);
  }
}

export class FakePager {
  messages = [];

  async page(message) {
    this.messages.push(message);
  }
}

/** Timers that fire only when a test says so. */
export class FakeTimers {
  #pending = new Map();
  #nextId = 1;

  setTimeout = (callback, delayMs) => {
    const id = this.#nextId++;
    this.#pending.set(id, { callback, delayMs });
    return id;
  };

  clearTimeout = (id) => {
    this.#pending.delete(id);
  };

  get delays() {
    return [...this.#pending.values()].map(({ delayMs }) => delayMs);
  }

  /** Fires every timer that is pending right now and lets the work it starts settle. */
  async fire() {
    const due = [...this.#pending.values()];
    this.#pending.clear();
    for (const { callback } of due) {
      callback();
    }
    await settle();
  }
}

export class MemoryStorage {
  constructor(text = null) {
    this.text = text;
  }

  async read() {
    return this.text;
  }

  async write(text) {
    this.text = text;
  }
}

export class FakeLogger {
  lines = [];
  info = (line) => this.lines.push(line);
  warn = (line) => this.lines.push(line);
  error = (line) => this.lines.push(line);
}

/** Lets everything that does not wait for a held depot run to its end. */
export async function settle() {
  for (let turn = 0; turn < 20; turn += 1) {
    await new Promise((resolve) => setImmediate(resolve));
  }
}

/** A started app together with the fakes around it. */
export async function startApp() {
  const parts = {
    depot: new FakeDepot(),
    printer: new FakePrinter(),
    pager: new FakePager(),
    timers: new FakeTimers(),
    storage: new MemoryStorage(),
    logger: new FakeLogger(),
    clock: { now: () => NOON },
  };
  const app = createApp(parts);
  await app.start();
  const get = (path) => app.handle({ method: 'GET', path });
  return { app, get, ...parts };
}
