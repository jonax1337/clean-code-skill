import assert from "node:assert/strict";
import { createPartFinder } from "../src/index.js";

const TYPING_PAUSE_MS = 250;

function createManualTimers() {
  const pending = new Map();
  let now = 0;
  let lastId = 0;
  return {
    setTimeout(callback, delay = 0) {
      lastId += 1;
      pending.set(lastId, { callback, due: now + delay });
      return lastId;
    },
    clearTimeout(id) {
      pending.delete(id);
    },
    advance(milliseconds) {
      now += milliseconds;
      for (const [id, { callback, due }] of [...pending]) {
        if (due <= now) {
          pending.delete(id);
          callback();
        }
      }
    },
  };
}

/** Lets everything that waits for a promise catch up. */
export async function settle() {
  for (let turn = 0; turn < 3; turn += 1) {
    await new Promise((resolve) => setImmediate(resolve));
  }
}

/**
 * A parts API that behaves as the README says: cursors are only valid with the search they were issued for.
 * `catalogue` maps a search text to its pages, each a list of SKUs. Nothing is answered before the test says so.
 */
function createPartsService(catalogue, { rejectOnAbort }) {
  const requests = [];
  const cursors = new Map();
  const refused = [];

  function answerTo(params) {
    const search = JSON.stringify([params.get("q"), params.get("in_stock"), params.get("limit")]);
    const cursor = params.get("cursor");
    const position = cursor === null ? { search, page: 0 } : cursors.get(cursor);
    if (position?.search !== search) {
      refused.push(params.toString());
      return { ok: false, status: 400, json: async () => ({}) };
    }
    const pages = catalogue[params.get("q")] ?? [[]];
    const next = position.page + 1;
    let nextCursor = null;
    if (next < pages.length) {
      nextCursor = `${Buffer.from(search).toString("base64")}+/${next}==`;
      cursors.set(nextCursor, { search, page: next });
    }
    const items = pages[position.page].map((sku) => ({ sku, name: `Part ${sku}`, price_cents: 1000, stock: 5 }));
    return { ok: true, status: 200, json: async () => ({ items, next_cursor: nextCursor }) };
  }

  function fetch(url, { signal } = {}) {
    return new Promise((resolve, reject) => {
      const params = new URL(url).searchParams;
      const request = {
        q: params.get("q"),
        inStock: params.get("in_stock"),
        cursor: params.get("cursor"),
        signal,
        open: true,
        async reply() {
          request.open = false;
          resolve(answerTo(params));
          await settle();
        },
        async replyStatus(status) {
          request.open = false;
          resolve({ ok: false, status, json: async () => ({}) });
          await settle();
        },
        async fail() {
          request.open = false;
          reject(new TypeError("fetch failed"));
          await settle();
        },
      };
      if (rejectOnAbort) {
        signal?.addEventListener("abort", () => {
          request.open = false;
          reject(new DOMException("This operation was aborted", "AbortError"));
        });
      }
      requests.push(request);
    });
  }

  return { fetch, requests, refused };
}

/** A finder on a parts service, with shortcuts for what a clerk and the network do. */
export function setUp(catalogue, { rejectOnAbort = false } = {}) {
  const timers = createManualTimers();
  const { fetch, requests, refused } = createPartsService(catalogue, { rejectOnAbort });
  const finder = createPartFinder({ fetch, baseUrl: "https://parts.test/api", timers });

  async function pause() {
    timers.advance(TYPING_PAUSE_MS);
    await settle();
  }

  async function replyAll() {
    for (let open = requests.filter((r) => r.open); open.length > 0; open = requests.filter((r) => r.open)) {
      for (const request of open) {
        await request.reply();
      }
    }
  }

  /** Types a text, waits for the pause and has everything answered. */
  async function show(text) {
    finder.input(text);
    await pause();
    await replyAll();
  }

  /** Asks for the next page and returns the one request that this must lead to. */
  async function startPage() {
    const before = requests.length;
    finder.loadMore();
    await settle();
    assert.equal(requests.length, before + 1, "loadMore() sends one request");
    return requests.at(-1);
  }

  /** Loads pages for as long as the state says that there are more. */
  async function loadToTheEnd() {
    for (let page = 0; finder.getState().hasMore; page += 1) {
      assert.ok(page < 10, "hasMore never becomes false");
      finder.loadMore();
      await settle();
      await replyAll();
    }
  }

  return { finder, requests, refused, pause, replyAll, show, startPage, loadToTheEnd };
}

export function skus(finder) {
  return finder.getState().parts.map((part) => part.sku);
}

/** The list is exactly this, nothing is loading, and nothing went wrong. An empty list means an empty box here. */
export function assertShows(finder, expected, { hasMore }) {
  const state = finder.getState();
  assert.deepEqual(skus(finder), expected);
  assert.equal(state.hasMore, hasMore, "hasMore");
  assert.equal(state.loadingMore, false, "loadingMore");
  assert.equal(state.error, null, "error");
  assert.equal(state.status, expected.length > 0 ? "ready" : "idle", "status");
}
