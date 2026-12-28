import { describeError } from "./errors.js";
import { isSearchable, normalizeQuery } from "./query.js";
import { createRecentSearches } from "./recent-searches.js";
import { createStore } from "./store.js";

const TYPING_PAUSE_MS = 250;
const RECENT_SEARCHES = 10;
const NO_HIGHLIGHT = -1;

/** The search behind the box; the README describes the methods and the state. */
export function createPartSearch({ api, timers = globalThis }) {
  const store = createStore({
    query: "",
    inStockOnly: false,
    status: "idle",
    parts: [],
    highlighted: NO_HIGHLIGHT,
    error: null,
  });
  const recent = createRecentSearches(RECENT_SEARCHES);
  let typingTimer = null;
  let request = null;
  let closed = false;

  function input(text) {
    if (closed) {
      return;
    }
    store.update({ query: text });
    startSearch(TYPING_PAUSE_MS);
  }

  function setInStockOnly(inStockOnly) {
    if (closed || inStockOnly === store.getState().inStockOnly) {
      return;
    }
    store.update({ inStockOnly });
    startSearch(0);
  }

  function startSearch(pauseMs) {
    dropPending();
    const { query, inStockOnly } = store.getState();
    const search = { query: normalizeQuery(query), inStockOnly };
    if (!isSearchable(search.query)) {
      store.update({ status: "idle", parts: [], highlighted: NO_HIGHLIGHT, error: null });
      return;
    }
    const known = recent.recall(search);
    if (known) {
      showParts(known);
    } else if (pauseMs > 0) {
      store.update({ status: "waiting", error: null });
      typingTimer = timers.setTimeout(() => runSearch(search), pauseMs);
    } else {
      runSearch(search);
    }
  }

  async function runSearch(search) {
    const current = new AbortController();
    request = current;
    store.update({ status: "loading", error: null });
    try {
      const { parts } = await api.searchParts({ ...search, signal: current.signal });
      if (request === current) {
        recent.remember(search, parts);
        showParts(parts);
      }
    } catch (error) {
      if (request === current) {
        store.update({ status: "failed", error: describeError(error) });
      }
    }
  }

  function showParts(parts) {
    store.update({ status: "ready", parts, highlighted: NO_HIGHLIGHT, error: null });
  }

  function dropPending() {
    timers.clearTimeout(typingTimer);
    request?.abort();
    request = null;
  }

  function moveHighlight(step) {
    const { parts, highlighted } = store.getState();
    const next = Math.min(Math.max(highlighted + step, 0), parts.length - 1);
    if (!closed && next !== highlighted) {
      store.update({ highlighted: next });
    }
  }

  function highlightedPart() {
    const { parts, highlighted } = store.getState();
    return parts[highlighted] ?? null;
  }

  function close() {
    closed = true;
    dropPending();
  }

  return {
    input,
    setInStockOnly,
    moveHighlight,
    highlightedPart,
    clear: () => input(""),
    close,
    getState: store.getState,
    subscribe: store.subscribe,
  };
}
