import { createPartFinder } from "../src/index.js";

export const TYPING_PAUSE_MS = 250;

/** Timers that only move when a test calls `advance`. */
export function createManualTimers() {
  const pending = new Map();
  let now = 0;
  let lastId = 0;
  return {
    setTimeout(callback, delay) {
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

/** A `fetch` that records its calls and leaves it to the test when and how each one is answered. */
export function createScriptedFetch() {
  const calls = [];
  function fetch(url, { signal } = {}) {
    return new Promise((resolve, reject) => {
      calls.push({
        params: new URL(url).searchParams,
        signal,
        answer: (items, nextCursor = null) =>
          settle(() => resolve({ ok: true, status: 200, json: async () => ({ items, next_cursor: nextCursor }) })),
        answerStatus: (status) => settle(() => resolve({ ok: false, status, json: async () => ({}) })),
        fail: (error = new TypeError("fetch failed")) => settle(() => reject(error)),
      });
    });
  }
  return { fetch, calls };
}

/** Runs the step and lets everything that waits for a promise catch up. */
export async function settle(step = () => {}) {
  step();
  await new Promise((resolve) => setImmediate(resolve));
}

export function item(sku, overrides = {}) {
  return { sku, name: `Part ${sku}`, price_cents: 1000, stock: 5, ...overrides };
}

export function skus(state) {
  return state.parts.map((part) => part.sku);
}

/** A finder on scripted surroundings, with `search` to type a text and wait for the pause. */
export function setUpFinder() {
  const timers = createManualTimers();
  const { fetch, calls } = createScriptedFetch();
  const finder = createPartFinder({ fetch, baseUrl: "https://parts.test/api", timers });
  async function search(text) {
    finder.input(text);
    await settle(() => timers.advance(TYPING_PAUSE_MS));
    return calls.at(-1);
  }
  return { finder, timers, calls, search };
}
