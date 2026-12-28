import { HttpError } from './errors.js';
import { ReceiptSync } from './receipt-sync.js';
import { Scheduler } from './scheduler.js';
import { StockStore } from './stock-store.js';
import { SyncRunner } from './sync-runner.js';

const MS_PER_MINUTE = 60_000;
const DEFAULT_INTERVAL_MINUTES = 15;

const systemTimers = { setTimeout: globalThis.setTimeout, clearTimeout: globalThis.clearTimeout };
const systemClock = { now: () => new Date() };

/** The service without its HTTP layer: `start()` it, pass requests to `handle()`, `close()` it. */
export function createApp({
  depot,
  printer,
  pager,
  storage,
  logger,
  timers = systemTimers,
  clock = systemClock,
  intervalMinutes = DEFAULT_INTERVAL_MINUTES,
}) {
  const store = new StockStore(storage);
  const sync = new ReceiptSync({ depot, store, printer, logger });
  const runner = new SyncRunner({ sync, pager, clock, logger });
  const scheduler = new Scheduler({ runner, timers, intervalMs: intervalMinutes * MS_PER_MINUTE });
  const syncStatus = () => ({ intervalMinutes, lastRun: runner.lastRun });

  const routes = [
    { method: 'GET', path: /^\/stock$/, answer: () => ({ levels: store.levels() }) },
    { method: 'GET', path: /^\/stock\/(?<sku>[\w-]+)$/, answer: ({ sku }) => stockLevel(store, sku) },
    { method: 'GET', path: /^\/sync$/, answer: syncStatus },
    { method: 'POST', path: /^\/sync$/, answer: () => syncNow(runner, syncStatus) },
  ];

  return {
    async start() {
      await store.open();
      scheduler.start();
    },

    /** Answers `{ method, path }` with `{ status, body }`. */
    async handle({ method, path }) {
      try {
        const { route, params } = findRoute(routes, method, path);
        return { status: 200, body: await route.answer(params) };
      } catch (error) {
        if (error instanceof HttpError) {
          return { status: error.status, body: { error: error.message } };
        }
        logger.error(`${method} ${path} failed: ${error.message}`);
        return { status: 500, body: { error: 'internal error' } };
      }
    },

    async close() {
      scheduler.stop();
      await runner.idle();
      store.close();
    },
  };
}

async function syncNow(runner, syncStatus) {
  const { outcome, error } = await runner.run();
  if (outcome === 'failed') {
    throw new HttpError(502, `receipt sync failed: ${error}`);
  }
  return syncStatus();
}

function stockLevel(store, sku) {
  const quantity = store.levels()[sku];
  if (quantity === undefined) {
    throw new HttpError(404, `unknown product ${sku}`);
  }
  return { sku, quantity };
}

function findRoute(routes, method, path) {
  const candidates = routes.filter((route) => route.path.test(path));
  if (candidates.length === 0) {
    throw new HttpError(404, `no route ${path}`);
  }
  const route = candidates.find((candidate) => candidate.method === method);
  if (route === undefined) {
    throw new HttpError(405, `${path} does not support ${method}`);
  }
  return { route, params: route.path.exec(path).groups ?? {} };
}
