import { describeError } from "./errors.js";
import { isSearchable, normalizeQuery } from "./query.js";
import { createRecentSearches } from "./recent-searches.js";
import { createStore } from "./store.js";

const TYPING_PAUSE_MS = 250;
const RECENT_SEARCHES = 10;
const NO_HIGHLIGHT = -1;
const NO_MORE_PAGES = { hasMore: false, loadingMore: false };

/** The search behind the box; the README describes the methods and the state. */
export function createPartSearch({ api, timers = globalThis }) {
  const store = createStore({
    query: "",
    inStockOnly: false,
    status: "idle",
    parts: [],
    highlighted: NO_HIGHLIGHT,
    error: null,
    ...NO_MORE_PAGES,
  });
  const recent = createRecentSearches(RECENT_SEARCHES);
  let typingTimer = null;
  let request = null;
  // Where the list goes on: the search it came from and the cursor. Null while there is nothing to go on with.
  let nextPage = null;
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
      store.update({ status: "idle", parts: [], highlighted: NO_HIGHLIGHT, error: null, ...NO_MORE_PAGES });
      return;
    }
    const known = recent.recall(search);
    if (known) {
      showResult(search, known);
    } else if (pauseMs > 0) {
      store.update({ status: "waiting", error: null, ...NO_MORE_PAGES });
      typingTimer = timers.setTimeout(() => runSearch(search), pauseMs);
    } else {
      runSearch(search);
    }
  }

  async function runSearch(search) {
    const current = new AbortController();
    request = current;
    store.update({ status: "loading", error: null, ...NO_MORE_PAGES });
    try {
      const result = await api.searchParts({ ...search, signal: current.signal });
      if (request === current) {
        recent.remember(search, result);
        showResult(search, result);
      }
    } catch (error) {
      if (request === current) {
        store.update({ status: "failed", error: describeError(error) });
      }
    }
  }

  function showResult(search, result) {
    showPages(search, result, { status: "ready", highlighted: NO_HIGHLIGHT, error: null });
  }

  function showPages(search, { parts, nextCursor }, changes = {}) {
    nextPage = nextCursor === null ? null : { search, cursor: nextCursor };
    store.update({ ...changes, parts, hasMore: nextPage !== null, loadingMore: false });
  }

  async function loadMore() {
    if (closed || nextPage === null || store.getState().loadingMore) {
      return;
    }
    const { search, cursor } = nextPage;
    const current = new AbortController();
    request = current;
    store.update({ loadingMore: true, error: null });
    try {
      const page = await api.searchParts({ ...search, cursor, signal: current.signal });
      if (request === current) {
        const result = { parts: withNewParts(store.getState().parts, page.parts), nextCursor: page.nextCursor };
        recent.remember(search, result);
        showPages(search, result);
      }
    } catch (error) {
      if (request === current) {
        store.update({ loadingMore: false, error: describeError(error) });
      }
    }
  }

  function dropPending() {
    timers.clearTimeout(typingTimer);
    request?.abort();
    request = null;
    nextPage = null;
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
    loadMore,
    moveHighlight,
    highlightedPart,
    clear: () => input(""),
    close,
    getState: store.getState,
    subscribe: store.subscribe,
  };
}

/** The ranking can shift between two requests, so a page may repeat parts that are already in the list. */
function withNewParts(parts, page) {
  const known = new Set(parts.map((part) => part.sku));
  return [...parts, ...page.filter((part) => !known.has(part.sku))];
}
