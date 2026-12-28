/** Remembers the results of the last few searches, so that going back to one needs no request. */
export function createRecentSearches(capacity) {
  const results = new Map();

  function recall(search) {
    return results.get(keyOf(search));
  }

  function remember(search, result) {
    const key = keyOf(search);
    results.delete(key);
    results.set(key, result);
    if (results.size > capacity) {
      const [oldest] = results.keys();
      results.delete(oldest);
    }
  }

  return { recall, remember };
}

function keyOf({ query, inStockOnly }) {
  return JSON.stringify([query, inStockOnly]);
}
